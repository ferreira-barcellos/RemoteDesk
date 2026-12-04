#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aplica a marca "Remote Desk" sobre uma cópia do código-fonte do RustDesk 1.5.x (AGPL-3.0).

Uso (o workflow já chama isto sozinho):
    python3 aplicar-marca.py --raiz <pasta-do-rustdesk> --marca <esta-pasta> --repo-url <url-do-seu-repo>

Servidor próprio (opcional): defina RD_SERVIDOR e RD_CHAVE no ambiente (ou --servidor/--chave).
Sem eles, o cliente continua usando os servidores públicos do RustDesk.

Cada alteração confere se o trecho esperado existe exatamente uma vez. Se a estrutura do
RustDesk mudar, o script PARA com uma mensagem clara em vez de gerar um programa quebrado.
"""
import argparse
import os
import re
import shutil
import sys
from pathlib import Path

# ----------------------------------------------------------------------------
# Identidade da marca (edite aqui se quiser mudar algo)
# ----------------------------------------------------------------------------
NOME = "Remote Desk"             # nome mostrado ao usuário
NOME_APP = "RemoteDesk"          # identificador técnico: .exe instalado, pasta, serviço do Windows
AUTOR = "Carlos Barcellos"
ANO = "2026"
LINKEDIN = "https://www.linkedin.com/in/carlos-barcellos1982/"
UPSTREAM_NOME = "RustDesk"
UPSTREAM_DONO = "Purslane Tech Pte. Ltd."


class ErroMarca(Exception):
    pass


def ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return f.read()


def gravar(caminho, texto):
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        f.write(texto)


def eol_de(texto):
    return "\r\n" if "\r\n" in texto else "\n"


def trocar(caminho, antigo, novo, vezes=1):
    """Troca texto literal, exigindo que ele apareça exatamente `vezes` vezes."""
    texto = ler(caminho)
    eol = eol_de(texto)
    antigo = antigo.replace("\n", eol)
    novo = novo.replace("\n", eol)
    achados = texto.count(antigo)
    if achados != vezes:
        raise ErroMarca(
            f"{caminho}: esperava {vezes} ocorrência(s) de {antigo[:70]!r} e achei {achados}. "
            "O RustDesk mudou nessa região; o script precisa ser atualizado."
        )
    gravar(caminho, texto.replace(antigo, novo))


def trocar_regex(caminho, padrao, novo, flags=0, vezes=1):
    texto = ler(caminho)
    achados = len(re.findall(padrao, texto, flags))
    if achados != vezes:
        raise ErroMarca(
            f"{caminho}: esperava {vezes} trecho(s) para /{padrao[:60]}/ e achei {achados}. "
            "O RustDesk mudou nessa região; o script precisa ser atualizado."
        )
    gravar(caminho, re.sub(padrao, novo, texto, flags=flags))


def trocar_valor_metadado(caminho, chave, valor, estilo):
    """Troca valores de versão do Windows em Runner.rc ('rc') ou Cargo.toml ('toml')."""
    if estilo == "rc":
        padrao = r'(VALUE\s+"%s",\s*)"[^"]*"' % re.escape(chave)
    else:
        padrao = r'(?m)^(%s\s*=\s*)"[^"]*"' % re.escape(chave)
    trocar_regex(caminho, padrao, lambda m: m.group(1) + '"' + valor + '"')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", required=True, help="pasta raiz do código do RustDesk")
    ap.add_argument("--marca", default=str(Path(__file__).resolve().parent), help="pasta 'marca' deste kit")
    ap.add_argument("--repo-url", default="", help="URL do seu repositório (oferta do código-fonte, exigida pela AGPL)")
    ap.add_argument("--servidor", default=os.environ.get("RD_SERVIDOR", ""))
    ap.add_argument("--chave", default=os.environ.get("RD_CHAVE", ""))
    args = ap.parse_args()

    raiz = Path(args.raiz).resolve()
    logo = Path(args.marca).resolve() / "logo"
    repo_url = args.repo_url.strip()
    if not repo_url:
        gh = os.environ.get("GITHUB_SERVER_URL", ""), os.environ.get("GITHUB_REPOSITORY", "")
        repo_url = "/".join(gh) if all(gh) else ""
    if not repo_url:
        raise ErroMarca("Informe --repo-url: a AGPL exige oferecer o código-fonte de quem usa o programa.")
    if not re.fullmatch(r"https://[A-Za-z0-9._~:/?#@!$&()*+,;=%-]+", repo_url) or "'" in repo_url:
        raise ErroMarca(f"--repo-url inválida: {repo_url!r}")

    for obrigatorio in ("libs/hbb_common/src/config.rs", "flutter/lib/desktop/pages/desktop_setting_page.dart",
                        "flutter/windows/runner/Runner.rc", "src/updater.rs"):
        if not (raiz / obrigatorio).is_file():
            raise ErroMarca(
                f"Não achei {obrigatorio} em {raiz}. Os submódulos foram baixados "
                "(checkout com submodules: recursive)?"
            )

    # 1) Nome do aplicativo (identificador técnico) ---------------------------------
    config_rs = raiz / "libs/hbb_common/src/config.rs"
    trocar(config_rs,
           'pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
           f'pub static ref APP_NAME: RwLock<String> = RwLock::new("{NOME_APP}".to_owned());')

    # 2) Servidor próprio embutido (opcional) ------------------------------------
    if bool(args.servidor) != bool(args.chave):
        raise ErroMarca("Defina RD_SERVIDOR e RD_CHAVE juntos (ou nenhum dos dois).")
    if args.servidor:
        if not re.fullmatch(r"[A-Za-z0-9.-]+", args.servidor):
            raise ErroMarca("RD_SERVIDOR deve ser só o IP ou domínio, sem porta e sem http://")
        if not re.fullmatch(r"[A-Za-z0-9+/=]+", args.chave):
            raise ErroMarca("RD_CHAVE contém caracteres inesperados; cole só o conteúdo de id_ed25519.pub")
        trocar(config_rs,
               'pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
               f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{args.servidor}"];')
        trocar_regex(config_rs, r'pub const RS_PUB_KEY: &str = "[^"]*";',
                     f'pub const RS_PUB_KEY: &str = "{args.chave}";')
        # servidor padrão "de produção": faz o app saber que NÃO usa o servidor público
        # (some o aviso "configure seu próprio servidor" no rodapé)
        trocar(config_rs,
               'pub static ref PROD_RENDEZVOUS_SERVER: RwLock<String> = RwLock::new("".to_owned());',
               f'pub static ref PROD_RENDEZVOUS_SERVER: RwLock<String> = RwLock::new("{args.servidor}".to_owned());')
        print(f"  servidor embutido: {args.servidor}")
    else:
        print("  sem servidor próprio: usará os servidores públicos do RustDesk")

    # 3) Nunca atualizar para o RustDesk original ---------------------------------
    trocar(raiz / "src/updater.rs",
           "fn check_update(manually: bool) -> ResultType<()> {\n",
           "fn check_update(manually: bool) -> ResultType<()> {\n"
           f"    // {NOME}: nunca baixar/instalar atualizações do {UPSTREAM_NOME} original.\n"
           "    if crate::is_custom_client() {\n"
           "        return Ok(());\n"
           "    }\n")

    # 3b) Textos da interface: "RustDesk" nas traduções vira "Remote Desk" (com espaço).
    # O identificador técnico (APP_NAME = RemoteDesk) NÃO muda: ele nomeia arquivo, pasta, serviço e
    # é usado pelo próprio programa para achar a janela principal.
    trocar(raiz / "src/lang.rs",
           "let app_name = crate::get_app_name();",
           f'let app_name = String::from("{NOME}");')

    # 4) Tela "Sobre": copyright, LinkedIn e código-fonte ---------------------------------
    sobre = raiz / "flutter/lib/desktop/pages/desktop_setting_page.dart"
    trocar(sobre,
           r"""'Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\n$license',""",
           r"""'%s © ${DateTime.now().toString().substring(0, 4)} %s\nBaseado no %s © %s (AGPL-3.0)\n$license',"""
           % (NOME, AUTOR, UPSTREAM_NOME, UPSTREAM_DONO))
    padrao_links = (
        r"InkWell\(\s*onTap: \(\) \{\s*launchUrlString\('https://rustdesk\.com/privacy\.html'\);"
        r".*?launchUrlString\('https://rustdesk\.com'\);\s*\},\s*child: Text\(\s*translate\('Website'\),"
        r"\s*style: linkStyle,\s*\)\.marginSymmetric\(vertical: 4\.0\)\),"
    )
    novos_links = (
        "InkWell(\n"
        "    onTap: () {\n"
        f"      launchUrlString('{LINKEDIN}');\n"
        "    },\n"
        f"    child: Text('LinkedIn: {AUTOR}', style: linkStyle).marginSymmetric(vertical: 4.0)),"
    )
    texto = ler(sobre)
    eol = eol_de(texto)
    if len(re.findall(padrao_links, texto, re.S)) != 1:
        raise ErroMarca(f"{sobre}: bloco de links 'Privacy Statement/Website' não encontrado; script precisa ser atualizado.")
    gravar(sobre, re.sub(padrao_links, lambda m: novos_links.replace("\n", eol), texto, flags=re.S))

    # Link de código-fonte (exigido pela AGPL) dentro do bloco azul do copyright, logo abaixo do texto.
    padrao_bloco = r"(\$license',\s*style: const TextStyle\(color: Colors\.white\),\s*\),)"
    link_fonte = (
        "\nInkWell(\n"
        "    onTap: () {\n"
        f"      launchUrlString('{repo_url}');\n"
        "    },\n"
        "    child: const Text('Licença e código-fonte (AGPL-3.0)',\n"
        "        style: TextStyle(\n"
        "            color: Colors.white, decoration: TextDecoration.underline)),\n"
        "),"
    )
    texto = ler(sobre)
    eol = eol_de(texto)
    if len(re.findall(padrao_bloco, texto)) != 1:
        raise ErroMarca(f"{sobre}: bloco azul do copyright não encontrado; script precisa ser atualizado.")
    gravar(sobre, re.sub(padrao_bloco, lambda m: m.group(1) + link_fonte.replace("\n", eol), texto))

    # 4b) Cartão "Instalar" da tela inicial: texto mais simples (sem o aviso de UAC) e cores da marca.
    # O botão Instalar PRECISA continuar existindo: é por ele que o mesmo .exe vira instalador.
    home = raiz / "flutter/lib/desktop/pages/desktop_home_page.dart"
    trocar(home,
           'bind.isOutgoingOnly() ? "" : "install_tip"',
           'bind.isOutgoingOnly() ? "" : "Para o suporte remoto funcionar por completo, instale o %s neste computador."' % NOME)
    trocar(home, "Color.fromARGB(255, 226, 66, 188)", "Color.fromARGB(255, 10, 77, 179)")
    trocar(home, "Color.fromARGB(255, 244, 114, 124)", "Color.fromARGB(255, 0, 140, 160)")

    # 4c) Tela inicial: remove o "Desenvolvido por RustDesk" (o crédito e a licença continuam na tela "Sobre").
    trocar(raiz / "flutter/lib/common.dart",
           """if (bind.mainGetBuildinOption(key: "hide-powered-by-me") == 'Y') {""",
           """if (bind.mainGetBuildinOption(key: "hide-powered-by-me") == 'Y' || true) {""")

    # 5) Metadados do .exe do Windows (aparecem em Propriedades e no Gerenciador de Tarefas) ---------
    copyright_exe = f"{NOME} © {ANO} {AUTOR}. Baseado no {UPSTREAM_NOME} (AGPL-3.0)."
    rc = raiz / "flutter/windows/runner/Runner.rc"
    trocar_valor_metadado(rc, "CompanyName", AUTOR, "rc")
    trocar_valor_metadado(rc, "FileDescription", NOME, "rc")
    trocar_valor_metadado(rc, "LegalCopyright", copyright_exe, "rc")
    trocar_valor_metadado(rc, "ProductName", NOME, "rc")
    for toml in ("Cargo.toml", "libs/portable/Cargo.toml"):
        t = raiz / toml
        trocar_valor_metadado(t, "LegalCopyright", copyright_exe, "toml")
        trocar_valor_metadado(t, "ProductName", NOME, "toml")
        trocar_valor_metadado(t, "FileDescription", NOME, "toml")
        if re.search(r'(?m)^CompanyName\s*=', ler(t)):
            trocar_valor_metadado(t, "CompanyName", AUTOR, "toml")

    # 6) Ícones e logos --------------------------------------------------------
    destinos = {
        "icon-1024.png": ["res/icon.png"],
        "icon-256.png": ["res/128x128@2x.png", "flutter/assets/icon.png"],
        "icon-128.png": ["res/128x128.png"],
        "icon-64.png": ["res/64x64.png"],
        "icon-32.png": ["res/32x32.png"],
        "icon.ico": ["res/icon.ico", "res/tray-icon.ico",
                     "flutter/windows/runner/resources/app_icon.ico", "flutter/assets/icon.ico"],
        "remote-desk-icon.svg": ["flutter/assets/icon.svg"],
        "logo_light.png": ["flutter/assets/logo_light.png"],
        "logo_dark.png": ["flutter/assets/logo_dark.png"],
    }
    for origem, lista in destinos.items():
        src = logo / origem
        if not src.is_file():
            raise ErroMarca(f"Arquivo de logo ausente: {src}")
        for rel in lista:
            dst = raiz / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)

    print(f"Marca '{NOME}' aplicada com sucesso em {raiz}")


if __name__ == "__main__":
    try:
        main()
    except ErroMarca as e:
        print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
