#!/usr/bin/env bash
# Instala Docker (se faltar), sobe o servidor RustDesk e mostra a chave pública.
# Pensado para Ubuntu 22.04/24.04 (imagem recomendada na Oracle Cloud).
# Uso:  ./instalar-servidor.sh <ip-publico-ou-dominio>
set -euo pipefail

SERVER_HOST="${1:-}"
if [ -z "$SERVER_HOST" ]; then
  echo "Uso: $0 <ip-publico-ou-dominio>"
  exit 1
fi

cd "$(dirname "$0")"

if ! command -v docker >/dev/null 2>&1; then
  echo ">> Instalando Docker..."
  curl -fsSL https://get.docker.com | sudo sh
fi
sudo systemctl enable --now docker

echo ">> Liberando portas no firewall da própria máquina..."
if command -v ufw >/dev/null 2>&1 && sudo ufw status | grep -q "Status: active"; then
  sudo ufw allow 21115:21119/tcp
  sudo ufw allow 21116/udp
fi
if command -v iptables >/dev/null 2>&1; then
  sudo iptables -C INPUT -p tcp -m multiport --dports 21115:21119 -j ACCEPT 2>/dev/null \
    || sudo iptables -I INPUT 1 -p tcp -m multiport --dports 21115:21119 -j ACCEPT
  sudo iptables -C INPUT -p udp --dport 21116 -j ACCEPT 2>/dev/null \
    || sudo iptables -I INPUT 1 -p udp --dport 21116 -j ACCEPT
  if ! command -v netfilter-persistent >/dev/null 2>&1; then
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y iptables-persistent >/dev/null 2>&1 || true
  fi
  if command -v netfilter-persistent >/dev/null 2>&1; then
    sudo netfilter-persistent save >/dev/null 2>&1 || true
  else
    echo "AVISO: regras do iptables não foram salvas; podem sumir após reiniciar."
  fi
fi

echo "SERVER_HOST=$SERVER_HOST" > .env
mkdir -p data

echo ">> Subindo o servidor..."
sudo docker compose up -d

echo ">> Aguardando a chave ser gerada..."
for _ in $(seq 1 30); do
  [ -f data/id_ed25519.pub ] && break
  sleep 1
done

if [ ! -f data/id_ed25519.pub ]; then
  echo "A chave não apareceu. Veja os logs:  sudo docker compose logs"
  exit 1
fi

echo
echo "=============================================================="
echo " Servidor no ar em: $SERVER_HOST"
echo " Chave pública (use no gerar-clientes.ps1 como -Chave):"
echo
cat data/id_ed25519.pub
echo
echo "=============================================================="
echo "Lembretes:"
echo " - Libere TAMBÉM no painel da nuvem (Oracle: Security List/NSG):"
echo "   TCP 21115-21119 e UDP 21116."
echo " - Faça backup de data/id_ed25519 (chave PRIVADA) em local seguro."
