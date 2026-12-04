#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera .github/workflows/remote-desk-windows.yml a partir dos workflows oficiais do RustDesk.

O arquivo já vem pronto no kit; este script existe para você regenerá-lo numa versão nova do
RustDesk (veja o LEIA-ME). Ele reaproveita os passos oficiais de compilação do Windows x64 e:
  - baixa o código do RustDesk na versão fixada (env.VERSION) em vez de usar o próprio repositório;
  - baixa ESTE repositório (marca) e roda marca/aplicar-marca.py antes de compilar;
  - remove Android/Linux/macOS/arm64/MSI/assinatura (não usados aqui);
  - publica RemoteDesk-Instalador.exe e RemoteDesk-Portatil.exe nos Releases do repositório.

Uso:  python3 gerar-workflow.py <pasta-do-rustdesk-clonado> <arquivo-de-saida.yml>
Requer: pip install pyyaml
"""
import copy
import json
import sys
from pathlib import Path

import yaml

if len(sys.argv) != 3:
    sys.exit(__doc__)

up = Path(sys.argv[1]) / ".github" / "workflows"
saida = Path(sys.argv[2])


def carregar(nome):
    return yaml.safe_load((up / nome).read_text(encoding="utf-8"))


fb = carregar("flutter-build.yml")
br = carregar("bridge.yml")
tm = carregar("third-party-RustDeskTempTopMostWindow.yml")


def sub(obj, trocas):
    """Troca textos em toda a estrutura (via JSON)."""
    s = json.dumps(obj)
    for a, b in trocas.items():
        s = s.replace(json.dumps(a)[1:-1], json.dumps(b)[1:-1])
    return json.loads(s)


# --- env global ---------------------------------------------------------------
env = dict(fb["env"])
for k in ("ANDROID_SIGNING_KEY", "MACOS_P12_BASE64"):
    env.pop(k, None)
env.update({"UPLOAD_ARTIFACT": "true", "PUBLISH_UPDATE_METADATA": "false",
            "SIGN_BASE_URL": "-2", "TAG_NAME": "remote-desk"})
for k, v in br.get("env", {}).items():
    env.setdefault(k, v)
for k, v in tm.get("env", {}).items():
    env.setdefault(k, v)
versao = str(env["VERSION"])

# Deve ser IGUAL a NOME_APP em marca/aplicar-marca.py: o instalador do RustDesk exige que o processo
# em execução se chame <APP_NAME>.exe (senão a instalação copia "rustdesk.exe" e o atalho/serviço
# apontam para um arquivo que não existe).
NOME_APP = "RemoteDesk"

CHECKOUT_RUSTDESK = {"repository": "rustdesk/rustdesk", "ref": "${{ env.VERSION }}"}

# --- job: bridge ----------------------------------------------------------------
bridge = copy.deepcopy(br["jobs"]["generate_bridge"])
bridge["strategy"]["matrix"]["job"] = [
    j for j in bridge["strategy"]["matrix"]["job"] if j["artifact-name"] == "bridge-artifact"
]
assert len(bridge["strategy"]["matrix"]["job"]) == 1
n_checkout = 0
for st in bridge["steps"]:
    if st.get("name") == "Checkout source code":
        st["with"] = {**st.get("with", {}), **CHECKOUT_RUSTDESK}
        n_checkout += 1
assert n_checkout == 1, "checkout do bridge não encontrado"

# --- job: topmost (x64) ------------------------------------------------------------
topmost = sub(copy.deepcopy(tm["jobs"]["build-RustDeskTempTopMostWindow"]), {
    "${{ inputs.target }}": "windows-2022",
    "${{ inputs.platform }}": "x64",
    "${{ inputs.configuration }}": "Release",
    "${{ inputs.target_version }}": "Windows10",
    "${{ inputs.upload-artifact }}": "true",
})

# --- job: windows (x64) ------------------------------------------------------------
win = sub(copy.deepcopy(fb["jobs"]["build-for-windows-flutter"]), {
    "${{ inputs.upload-artifact }}": "true",
})
win["needs"] = ["topmost", "bridge"]
win["permissions"] = {"contents": "write"}
win["strategy"]["matrix"]["job"] = [j for j in win["strategy"]["matrix"]["job"] if j["arch"] == "x86_64"]
assert len(win["strategy"]["matrix"]["job"]) == 1

REMOVER = {
    "Force arm64 Dart SDK + engine", "Patch RustDesk sources for Flutter 3.44 (arm64)",
    "Set SODIUM_LIB_DIR (arm64)", "Run the Rust tests", "Upload unsigned", "Sign rustdesk files",
    "Verify Windows Flutter version", "Verify template payload signatures", "Build template packer",
    "Upload unsigned template packer", "Add MSBuild to PATH", "Build msi", "Build pre-built MSI template",
    "Upload unsigned msi template", "Sign rustdesk self-extracted file", "Upload signed Windows Flutter EXE",
    "Upload signed Windows Flutter MSI", "Publish Release",
}
passos, vistos = [], set()
sha_checkout = sha_upload = sha_release = None
for st in win["steps"]:
    nome = st.get("name", "")
    if nome == "Checkout source code":
        sha_checkout = st["uses"]
        st["with"] = {**st.get("with", {}), **CHECKOUT_RUSTDESK}
    if nome == "Upload unsigned":
        sha_upload = st["uses"]
    if nome == "Publish Release":
        sha_release = st["uses"]
    if nome in REMOVER:
        vistos.add(nome)
        continue
    if nome == "Build self-extracted executable":
        st["run"] = (
            "sed -i '/dpiAware/d' res/manifest.xml\n"
            f"mv ./rustdesk/rustdesk.exe ./rustdesk/{NOME_APP}.exe\n"
            "pushd ./libs/portable\n"
            "pip3 install -r requirements.txt\n"
            f"python3 ./generate.py -f ../../rustdesk/ -o . -e ../../rustdesk/{NOME_APP}.exe\n"
            "popd\n"
            "mkdir -p ./SignOutput\n"
            "mv ./target/release/rustdesk-portable-packer.exe ./SignOutput/RemoteDesk-Instalador.exe\n"
            "cp ./SignOutput/RemoteDesk-Instalador.exe ./SignOutput/RemoteDesk-Portatil.exe\n"
            "sha256sum ./SignOutput/*.exe\n"
        )
        st["name"] = "Build self-extracted executable (Remote Desk)"
    passos.append(st)
faltou = REMOVER - vistos
assert not faltou, f"passos esperados não encontrados no workflow oficial: {sorted(faltou)}"
assert sha_checkout and sha_upload and sha_release

# insere os passos da marca logo depois de "Restore bridge files"
idx = next(i for i, s in enumerate(passos) if s.get("name") == "Restore bridge files")
marca = [
    {"name": "Baixar a marca Remote Desk (este repositório)", "uses": sha_checkout, "with": {"path": "remote-desk-src"}},
    {
        "name": "Aplicar a marca Remote Desk",
        "shell": "bash",
        "env": {"RD_SERVIDOR": "${{ secrets.RD_SERVIDOR }}", "RD_CHAVE": "${{ secrets.RD_CHAVE }}"},
        "run": ("python3 remote-desk-src/marca/aplicar-marca.py --raiz . --marca remote-desk-src/marca "
                '--repo-url "$GITHUB_SERVER_URL/$GITHUB_REPOSITORY"\n'),
    },
]
passos[idx + 1:idx + 1] = marca

passos.append({
    "name": "Guardar os .exe como artefato",
    "uses": sha_upload,
    "with": {"name": "RemoteDesk-windows-x64", "path": "./SignOutput/*.exe"},
})
passos.append({
    "name": "Publicar nos Releases do repositório",
    "uses": sha_release,
    "with": {
        "tag_name": "${{ env.TAG_NAME }}",
        "name": "Remote Desk (build automático)",
        "prerelease": False,
        "files": "./SignOutput/RemoteDesk-Instalador.exe\n./SignOutput/RemoteDesk-Portatil.exe\n",
    },
})
win["steps"] = passos
win["name"] = "Compilar Remote Desk (Windows x64)"

# condições que viraram constantes ("true") ficam desnecessárias
for _job in (bridge, topmost, win):
    for _st in _job["steps"]:
        if str(_st.get("if", "")).strip().lower() == "true":
            del _st["if"]

doc = {
    "name": "Remote Desk - Windows x64",
    "on": {"workflow_dispatch": None},
    "env": env,
    "jobs": {"bridge": bridge, "topmost": topmost, "windows": win},
}


class Dumper(yaml.SafeDumper):
    pass


def repr_str(d, s):
    if "\n" in s:
        return d.represent_scalar("tag:yaml.org,2002:str", s, style="|")
    return d.represent_scalar("tag:yaml.org,2002:str", s)


Dumper.add_representer(str, repr_str)

cabecalho = (
    "# GERADO por ferramentas/gerar-workflow.py a partir dos workflows oficiais do RustDesk "
    f"{versao}.\n"
    "# Compila apenas o Windows x64 e publica RemoteDesk-Instalador.exe / RemoteDesk-Portatil.exe.\n"
    "# Para rodar: aba Actions > \"Remote Desk - Windows x64\" > Run workflow.\n"
)
texto = yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=10000)
texto = texto.replace("\n'on':", "\non:", 1).replace("on:\n  workflow_dispatch: null", "on:\n  workflow_dispatch:")
saida.parent.mkdir(parents=True, exist_ok=True)
saida.write_text(cabecalho + texto, encoding="utf-8")
print(f"gerado: {saida} ({len(passos)} passos no job windows)")
