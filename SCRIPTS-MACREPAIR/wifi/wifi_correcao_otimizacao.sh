#!/bin/zsh
# ==============================================================================
# OTIMIZAÇÃO E CORREÇÃO DE WI-FI (MACOS / APPLE SILICON)
# ==============================================================================

set -eo pipefail

echo "=== Correção e Otimização Wi-Fi macOS ==="
echo "Data: $(date)"
echo

# 1. Identifica a interface física dinamicamente
WIFI_DEVICE=$(networksetup -listallhardwareports 2>/dev/null | awk '/Hardware Port: (Wi-Fi|AirPort)/{getline; print $2}')
WIFI_DEVICE="${WIFI_DEVICE:-en0}"

# 2. Identifica o serviço lógico atrelado ao hardware
WIFI_SERVICE=$(networksetup -listnetworkserviceorder 2>/dev/null | awk -v dev="$WIFI_DEVICE" '
  $0 ~ "Device: " dev { print prev }
  { prev = $0 }
' | head -n 1 | sed -E 's/^\([0-9*]+\) //')
WIFI_SERVICE="${WIFI_SERVICE:-Wi-Fi}"

# Diretório de relatórios: prioriza pasta reports/ do projeto
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." 2>/dev/null && pwd || echo "$HOME")"
REPORTS_DIR="${PROJECT_ROOT}/reports"
mkdir -p "$REPORTS_DIR" 2>/dev/null || REPORTS_DIR="${HOME}/Desktop"
REPORT="${REPORTS_DIR}/wifi_pos_correcao_$(date +%Y%m%d_%H%M%S).txt"

echo "Interface física detectada: $WIFI_DEVICE"
echo "Serviço lógico detectado:  $WIFI_SERVICE"
echo

# 3. Ciclo de rádio seguro
echo "[1/5] Reiniciando interface de hardware ($WIFI_DEVICE)..."
networksetup -setairportpower "$WIFI_DEVICE" off 2>/dev/null || true
sleep 2.5
networksetup -setairportpower "$WIFI_DEVICE" on 2>/dev/null || true

# 4. Polling ativo para reassociação antes de renovar DHCP (evita race condition)
echo "[2/5] Aguardando reassociação do rádio e renovação DHCP..."
sleep 3
sudo ipconfig set "$WIFI_DEVICE" DHCP 2>/dev/null || true

echo -n "Aguardando atribuição de IP via DHCP"
ASSIGNED_IP=""
for ((i=1; i<=15; i++)); do
  ASSIGNED_IP=$(ipconfig getifaddr "$WIFI_DEVICE" 2>/dev/null || true)
  if [[ -n "$ASSIGNED_IP" ]]; then
    echo " -> [OK] IP: $ASSIGNED_IP (${i}s)"
    break
  fi
  echo -n "."
  sleep 1
done
if [[ -z "$ASSIGNED_IP" ]]; then
  echo " -> [AVISO] Timeout aguardando IP. Prosseguindo com verificações."
fi

# 5. Configuração DNS Dual-Stack (IPv4 + IPv6) com backup
echo "[3/5] Validando / Aplicando DNS Cloudflare Dual-Stack (IPv4 + IPv6)..."
CURRENT_DNS=$(networksetup -getdnsservers "$WIFI_SERVICE" 2>/dev/null || echo "empty")
echo "$CURRENT_DNS" > "/tmp/wifi_dns_backup.txt"
# Alinhado com o Workflow /auditoria-wifi: 1.1.1.1, 1.0.0.1, 2606:4700:4700::1111, 2606:4700:4700::1001
sudo networksetup -setdnsservers "$WIFI_SERVICE" 1.1.1.1 1.0.0.1 2606:4700:4700::1111 2606:4700:4700::1001 2>/dev/null || true

# 6. Flush do cache DNS e recarregamento do mDNSResponder
echo "[4/5] Limpando cache DNS e recarregando o mDNSResponder..."
dscacheutil -flushcache
sudo killall -HUP mDNSResponder 2>/dev/null || true

# 7. Otimização de parâmetros TCP de kernel (opcional / tolerante a falhas)
echo "[5/5] Ajustando parâmetros TCP do kernel para Apple Silicon..."
sudo sysctl -w net.inet.tcp.sendspace=1048576 2>/dev/null || true
sudo sysctl -w net.inet.tcp.recvspace=1048576 2>/dev/null || true

echo
echo "Gerando relatório completo pós-correção em $REPORT..."

# 8. Geração de Relatório com saída em tempo real (tee)
{
  echo "=== RELATÓRIO PÓS-CORREÇÃO WI-FI ==="
  date
  echo
  echo "Interface Física : $WIFI_DEVICE"
  echo "Serviço Lógico   : $WIFI_SERVICE"
  echo
  echo "=== TELEMETRIA DE RÁDIO (Sinal e Banda) ==="
  AIRPORT_BIN="/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport"
  if [[ -x "$AIRPORT_BIN" ]]; then
    "$AIRPORT_BIN" -I 2>/dev/null | grep -E "agrCtlRSSI|agrCtlNoise|lastTxRate|maxRate|channel|link auth|SSID|BSSID" || true
  fi
  if command -v wdutil &>/dev/null; then
    sudo wdutil info 2>/dev/null | grep -E "SSID|RSSI|Noise|Tx Rate|Channel|Security|PHY Mode|BSSID" || true
  fi
  echo
  echo "=== STATUS AWDL (AirDrop / Sidecar) ==="
  if ifconfig awdl0 &>/dev/null; then
    AWDL_STATUS=$(ifconfig awdl0 2>/dev/null | grep "status:" | awk '{print $2}')
    echo "Interface AWDL  : awdl0 (${AWDL_STATUS:-ativo})"
  else
    echo "Interface AWDL  : Inativa ou não detectada"
  fi
  echo
  echo "=== DNS ATIVO ==="
  networksetup -getdnsservers "$WIFI_SERVICE" 2>/dev/null || echo "Padrão DHCP"
  echo
  echo "=== ENDEREÇOS IP ==="
  ifconfig "$WIFI_DEVICE" | grep -E 'inet |inet6' || true
  echo
  echo "=== DHCP PACKET INFO ==="
  ipconfig getpacket "$WIFI_DEVICE" 2>/dev/null || echo "Nenhum pacote DHCP capturado"
  echo
  echo "=== PING ROUTER (Gateway Dinâmico) ==="
  ROUTER_IP=$(route -n get default 2>/dev/null | awk '/gateway:/{print $2}')
  if [[ -n "$ROUTER_IP" ]]; then
    echo "Gateway detectado: $ROUTER_IP"
    ping -c 5 -W 1500 "$ROUTER_IP" 2>/dev/null || echo "Sem resposta do gateway."
  else
    echo "Nenhum gateway detectado."
  fi
  echo
  echo "=== PING CLOUDFLARE (1.1.1.1) ==="
  ping -c 5 -W 1500 1.1.1.1 2>/dev/null || echo "Sem conexão com Cloudflare DNS."
} | tee "$REPORT"

echo
echo "✅ Processo concluído com sucesso."
echo "Relatório salvo em: $REPORT"
