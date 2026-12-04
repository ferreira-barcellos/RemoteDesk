# Remote Desk — kit de compilação

Compila, nos servidores gratuitos do GitHub, uma versão do RustDesk 1.5.3 com a marca **Remote Desk**:
nome, logo, copyright em nome de **Carlos Barcellos**, link do seu **LinkedIn** na tela "Sobre" e
atualização automática do RustDesk original desativada.

Resultado: dois arquivos `.exe` no Release do seu repositório:

- `RemoteDesk-Portatil.exe` → o cliente abre e usa, sem instalar.
- `RemoteDesk-Instalador.exe` → o cliente abre e clica em **Instalar** (instala com serviço).

Os dois são o mesmo programa, em duas cópias com nomes diferentes. É assim que o RustDesk funciona:
o mesmo `.exe` roda direto (portátil) ou instala quando você clica em Instalar.

```
remote-desk-build/
├─ LEIA-ME.md · SERVIDOR.md · LICENSE · NOTICE.md
├─ .github/workflows/remote-desk-windows.yml   ← compila só o Windows x64
├─ marca/
│  ├─ aplicar-marca.py                         ← nome, copyright, LinkedIn, ícones
│  └─ logo/                                    ← logo SVG/PNG/ICO (claro e escuro)
├─ servidor/                                   ← servidor próprio (docker-compose + instalador)
└─ ferramentas/gerar-workflow.py               ← para regerar o workflow numa versão nova
```

## 1. Direitos autorais e licença: o que dá e o que não dá

- **Dá:** o copyright das **suas** contribuições (marca, scripts, alterações) fica em seu nome, e o
  programa mostra "Remote Desk © Carlos Barcellos" e o seu LinkedIn.
- **Não dá:** tornar o programa proprietário ("todos os direitos reservados") ou apagar o crédito ao
  RustDesk. O RustDesk é **AGPL-3.0**, e uma versão modificada precisa continuar AGPL-3.0, com o
  código-fonte disponível a quem usa o programa. Por isso o repositório é público, tem o arquivo
  `LICENSE`, e a tela "Sobre" tem o link "Licença e código-fonte (AGPL-3.0)", dentro do bloco azul do
  copyright, apontando para o seu repositório.
- Você **pode** usar com clientes, cobrar pelo seu serviço de suporte e distribuir os `.exe`.
- **Nome e logo:** "Remote Desk" é um nome genérico e parecido com "Remote Desktop" (Microsoft) e com
  outras marcas do ramo. Antes de usá-lo comercialmente, pesquise no INPI. O logo foi gerado por mim
  para você; se quiser uma marca registrável e protegida, vale um designer e o registro no INPI.

## 2. Passo a passo

1. Crie uma conta em github.com (grátis).
2. Crie um repositório **público** chamado `remote-desk` (botão **New**). Público é obrigatório pela
   AGPL e dá minutos de compilação sem custo.
3. Em **Add file → Upload files**, arraste **todo o conteúdo** desta pasta (inclusive `.github`,
   `marca`, `ferramentas`, `LICENSE`, `NOTICE.md`, `LEIA-ME.md`) e clique em **Commit changes**.
4. Servidor próprio (opcional; veja o passo a passo completo em `SERVIDOR.md`): em **Settings → Secrets and variables → Actions → New repository
   secret**, crie `RD_SERVIDOR` (IP ou domínio, sem porta) e `RD_CHAVE` (conteúdo do
   `id_ed25519.pub`, veja o kit do servidor). Sem esses dois segredos, o Remote Desk usa os servidores
   públicos do RustDesk.
5. Aba **Actions → "Remote Desk - Windows x64" → Run workflow**.
6. Aguarde. Na primeira vez ele compila Rust e Flutter do zero e pode levar bastante tempo (calcule
   mais de uma hora). Os `.exe` aparecem em **Releases** (lado direito da página do repositório) e
   também como artefato da execução.
7. Se uma etapa ficar vermelha, abra-a, copie o final do log e me envie: na primeira compilação é
   comum precisar de um ajuste.

## 3. O que muda em relação ao RustDesk original

| Muda | Fica igual |
|---|---|
| Nome técnico `RemoteDesk` (arquivo instalado, pasta, serviço, título da janela) | Funcionamento, segurança e criptografia |
| Logo e ícones (janela, bandeja, atalhos) e logo na tela inicial | Alguns textos e menus ainda citam "RustDesk" |
| Tela "Sobre": copyright, LinkedIn e o link "Licença e código-fonte" dentro do bloco azul | Diversos links de ajuda ainda apontam para rustdesk.com |
| Nos textos da interface, "RustDesk" vira **"Remote Desk"** (com espaço) | O título da janela, no Alt+Tab e na barra de tarefas, continua `RemoteDesk` (veja abaixo) |
| Propriedades do `.exe`: empresa, descrição, copyright | Idiomas e traduções |
| Atualização automática do RustDesk desativada | |
| "Desenvolvido por RustDesk" removido da tela inicial (o crédito continua na tela "Sobre") | O link "Licença e código-fonte (AGPL-3.0)" na tela "Sobre" **não deve ser removido**: a AGPL exige oferecer o código a quem usa o programa |
| Cartão "Instalar" da tela inicial: texto simples, sem o aviso de UAC, nas cores da marca | O botão **Instalar** continua existindo |
| Com servidor próprio: some o aviso "configure seu próprio servidor" no rodapé | Sem servidor próprio, esse aviso continua aparecendo |
| Servidor/chave embutidos (se você criar os segredos) | |

O nome técnico é `RemoteDesk` (junto, sem espaço) de propósito: ele vira nome de arquivo, pasta e
serviço do Windows, e o espaço pode causar problemas de instalação. Ele também continua no título da
janela (Alt+Tab, barra de tarefas), porque o programa usa esse título para achar a janela principal
(por exemplo, ao abrir um link de conexão). Todo o resto da interface, o logo, a tela "Sobre" e as
propriedades do arquivo mostram **"Remote Desk"**, com espaço. Para mudar o nome técnico, edite
`NOME_APP` em `marca/aplicar-marca.py`.

### Sobre o cartão "Instalar" (antes era o aviso de UAC)

No modo portátil, o programa mostra um cartão com o botão **Instalar**. O botão **precisa continuar**: é
por ele que o mesmo `.exe` funciona como instalador. Por isso o kit troca o texto técnico sobre UAC por
uma frase simples, e o cartão some sozinho depois que o programa é instalado. Em modo portátil, o
técnico continua sem poder controlar janelas de administrador (as que pedem UAC) e a tela de login do
Windows. Para isso, o cliente precisa instalar o programa.

## 4. Teste antes de usar com cliente (numa VM ou PC seu)

- [ ] Portátil: abre, mostra ID e senha, o logo aparece e a conexão funciona.
- [ ] Instalador: instala, o serviço sobe, o atalho tem o ícone certo, e continua após reiniciar.
- [ ] Menu ⋮ → **Sobre**: mostra Remote Desk © Carlos Barcellos, o LinkedIn e, dentro do bloco azul, "Licença e código-fonte".
- [ ] Propriedades do `.exe` → **Detalhes**: empresa e copyright com seu nome.
- [ ] Servidor: confira em Configurações → Rede que é o seu (se usou os segredos).
- [ ] Não aparece aviso de atualização para o RustDesk original.

## 5. Avisos honestos

- **Não consegui compilar nem rodar nada num Windows.** Testei o `aplicar-marca.py` contra o código
  oficial do RustDesk 1.5.3 (inclusive com arquivos em formato Windows, CRLF) e validei o workflow com o
  `actionlint`, mas a compilação real só acontece no GitHub. Espere ajustar algo.
- **SmartScreen e antivírus:** o instalador oficial do RustDesk é assinado pelo certificado deles; o seu
  não será. O Windows tende a mostrar "O Windows protegeu o seu PC" (clique em *Mais informações → Executar
  assim mesmo*), e alguns antivírus marcam qualquer ferramenta de acesso remoto. Certificado de assinatura é
  pago. Avise o cliente e hospede o download no seu Release.
- Servidores públicos com cliente de marca própria funcionam, mas você depende de uma infraestrutura
  que não é sua. Se puder, use o servidor próprio (`SERVIDOR.md`) e crie os segredos.
- Mantenha o uso responsável: o programa continua pedindo aceite e mostrando a sessão ativa. Combine por
  escrito o que você pode acessar no computador do cliente.

## 6. Atualizou algum arquivo do kit? Recompile

Substitua o arquivo no GitHub (**Add file → Upload files**, arrastando de novo a pasta `marca`; arquivos
com o mesmo nome são substituídos) e rode **Actions → Remote Desk - Windows x64 → Run workflow**.
Cada compilação publica novos `.exe` no mesmo Release.

## 7. Atualizar para uma versão nova do RustDesk

```
git clone --depth 1 --branch <NOVA_TAG> --recurse-submodules https://github.com/rustdesk/rustdesk
pip install pyyaml
python3 ferramentas/gerar-workflow.py ./rustdesk .github/workflows/remote-desk-windows.yml
```

Se o `aplicar-marca.py` parar com "esperava 1 ocorrência...", o RustDesk mudou naquele ponto. Me envie
a mensagem que eu atualizo o script.

## 8. Problemas conhecidos

**O programa continua igual depois de recompilar** (tela antiga, "Desenvolvido por RustDesk" ainda aparece).
Quase sempre os arquivos novos não substituíram os antigos no repositório. Ao usar *Upload files*, arraste o
**conteúdo** da pasta `remote-desk-build` (selecione tudo o que está dentro dela), nunca a própria pasta: se
você arrastar a pasta, o GitHub cria `remote-desk-build/marca/...` e o workflow continua lendo o `marca/` antigo.
Na página principal do repositório devem aparecer, na raiz: `.github`, `marca`, `servidor`, `ferramentas`,
`LEIA-ME.md`, `SERVIDOR.md`, `LICENSE` e `NOTICE.md`. Confira também se o `Release` e a execução do workflow
são recentes.

**Erro ao instalar ("O Windows não pode encontrar ...\RemoteDesk.exe" ou "install failed with elevated exit code
9059").** O instalador do RustDesk exige que o programa em execução se chame `<nome técnico>.exe`
(`RemoteDesk.exe`). As primeiras compilações deixavam o arquivo como `rustdesk.exe`, então a instalação copiava
o programa com outro nome e o atalho e o serviço apontavam para um arquivo inexistente. O workflow atual
renomeia o arquivo antes de empacotar. Se uma tentativa de instalação falhou, limpe os restos antes de testar de
novo (Prompt de Comando como administrador):

```
sc stop RemoteDesk
sc delete RemoteDesk
taskkill /F /IM RemoteDesk.exe
rmdir /S /Q "C:\Program Files\RemoteDesk"
del "%PUBLIC%\Desktop\RemoteDesk.lnk"
rmdir /S /Q "%ProgramData%\Microsoft\Windows\Start Menu\Programs\RemoteDesk"
del "%ProgramData%\Microsoft\Windows\Start Menu\Programs\Startup\RemoteDesk Tray.lnk"
```

Mensagens como "serviço não existe" ou "arquivo não encontrado" nesses comandos são normais.
