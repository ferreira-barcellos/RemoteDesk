# Servidor próprio grátis para o Remote Desk

Com servidor próprio, o Remote Desk conecta pelo **seu** servidor (em vez dos públicos do RustDesk), o
aviso "configure seu próprio servidor" some do rodapé e você passa a controlar a infraestrutura.
Vamos usar a camada gratuita "Always Free" da Oracle Cloud. Confira os limites no site deles antes de
começar: eles mudaram em 2026 (a parte ARM do plano grátis foi reduzida). Para este servidor basta a
máquina pequena.

## 1. Criar o servidor

1. Crie a conta em `oracle.com/cloud/free`. Ela pede cartão para verificar identidade; dentro dos limites
   do Always Free não há cobrança. **A região principal não pode ser trocada depois**: escolha uma do
   Brasil (São Paulo ou Vinhedo).
2. *Compute → Instances → Create*: imagem **Ubuntu 24.04** (ou 22.04) e shape
   **VM.Standard.E2.1.Micro** (AMD, 1 GB, grátis). Se o shape não aparecer ou der "out of capacity", tente
   outro domínio de disponibilidade ou outro horário. Baixe a chave SSH e anote o **IP público**.
3. Na rede da instância (*VCN → Security List → Ingress Rules*), libere, de `0.0.0.0/0`:
   **TCP 21115–21119** e **UDP 21116**.
4. Envie a pasta `servidor` e rode o instalador (troque o IP):
   ```bash
   scp -i chave.key -r servidor ubuntu@SEU_IP:~/
   ssh -i chave.key ubuntu@SEU_IP
   cd servidor && ./instalar-servidor.sh SEU_IP
   ```
5. No final ele mostra a **chave pública**. Copie. Faça também backup do arquivo `data/id_ed25519`
   (chave **privada**): se ela for regenerada, todos os clientes compilados precisam ser refeitos.

## 2. Embutir o servidor no Remote Desk

1. No GitHub: repositório → **Settings → Secrets and variables → Actions → New repository secret**.
2. Crie `RD_SERVIDOR` com o **IP** do servidor (só o IP ou domínio, sem porta e sem `http://`).
3. Crie `RD_CHAVE` com o **conteúdo da chave pública** (uma linha, termina com `=`).
4. Rode **Actions → Remote Desk - Windows x64 → Run workflow** e baixe os `.exe` novos do Release.

## 3. Conferir

- Configurações → **Rede**: deve mostrar o seu servidor.
- Rodapé da tela inicial: o aviso de servidor público não aparece mais.
- Conecte dois computadores com o Remote Desk novo, de redes diferentes (por exemplo, um no 4G).

## Cuidados

- O IP muda se você recriar a instância. Reserve um IP público ou use um domínio gratuito.
- Os `.exe` compilados com o servidor só conectam por ele. Se o servidor cair, ninguém conecta (até
  alterar o servidor em Configurações → Rede). Acompanhe o painel da Oracle: instâncias Always Free
  ociosas por muito tempo podem ser recolhidas, então confira as regras atuais.
- Atualizar o servidor: `sudo docker compose pull && sudo docker compose up -d`.
