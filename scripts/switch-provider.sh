#!/usr/bin/env bash
# ==============================================================================
# Script: switch-provider.sh
# Propósito: Procedimento de Troca Rápida de Provedores para Agentes de Código
# Suporte: Codex (App+CLI), Claude Code (CLI), Claude Desktop, Gemini/Antigravity,
#          Grok CLI (grokbuild), OpenCode, OpenClaw e Hermes via CC Switch & FreeLLMAPI
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
CCS_PY="$REPO_ROOT/.agents/skills/cc-switch/scripts/ccs.py"

if [[ ! -f "$CCS_PY" ]]; then
  echo "❌ Erro: script do CC Switch não encontrado em: $CCS_PY" >&2
  exit 1
fi

show_help() {
  cat << 'EOF'
Uso: ./scripts/switch-provider.sh <provedor> [app]

Provedores disponíveis:
  freellmapi | free | start   Ativa o proxy local FreeLLMAPI (http://127.0.0.1:31415)
  official   | prod | stop    Retorna para as APIs/ferramentas oficiais de cada aplicativo
  status     | current        Exibe o provedor ativo atual para cada agente

Aplicações suportadas (opcional, padrão: all):
  all                         Alterna todos os agentes principais (codex, claude, claude-desktop, gemini, grok)
  codex                       Codex Desktop App + Codex CLI
  claude | claude-cli         Claude Code CLI
  claude-desktop | claude-app Claude Desktop App
  claude-all                  Claude Code CLI + Claude Desktop App
  gemini | antigravity | agy  Gemini CLI / alias agy (Nota: Antigravity IDE usa auth própria)
  grok | grokbuild            Grok CLI (~/.grok/config.toml)
  opencode                    OpenCode CLI
  openclaw                    OpenClaw
  hermes                      Hermes

Exemplos:
  ./scripts/switch-provider.sh freellmapi all            # Ativa FreeLLMAPI em todos
  ./scripts/switch-provider.sh official codex             # Volta Codex (App+CLI) para OpenAI Official
  ./scripts/switch-provider.sh freellmapi claude-desktop  # Ativa FreeLLMAPI no Claude Desktop
  ./scripts/switch-provider.sh status                     # Verifica o status atual
EOF
}

TARGET_PROVIDER="${1:-}"
TARGET_APP="${2:-all}"

if [[ -z "$TARGET_PROVIDER" || "$TARGET_PROVIDER" == "--help" || "$TARGET_PROVIDER" == "-h" ]]; then
  show_help
  exit 0
fi

case "$TARGET_PROVIDER" in
  status|current|ls)
    echo "📊 Status dos Provedores Ativos (CC Switch):"
    python3 "$CCS_PY" current
    exit 0
    ;;
  freellmapi|free|start|on|enable)
    MODE="freellmapi"
    CODEX_PROV="FreeLLMAPI"
    CLAUDE_PROV="FreeLLMAPI"
    CLAUDE_DESKTOP_PROV="FreeLLMAPI"
    GEMINI_PROV="FreeLLMAPI"
    GROK_PROV="FreeLLMAPI"
    OPENCODE_PROV="FreeLLMAPI"
    OPENCLAW_PROV="FreeLLMAPI"
    HERMES_PROV="FreeLLMAPI"
    ;;
  official|prod|default|stop|off|disable)
    MODE="official"
    CODEX_PROV="OpenAI Official"
    CLAUDE_PROV="ClaudeAPI"
    CLAUDE_DESKTOP_PROV="Claude Desktop Official"
    GEMINI_PROV="default"
    GROK_PROV="Grok Official"
    OPENCODE_PROV="xai"
    OPENCLAW_PROV="DeepSeek"
    HERMES_PROV="Ollama"
    ;;
  *)
    echo "❌ Provedor inválido: '$TARGET_PROVIDER'. Use 'freellmapi', 'official' ou 'status'." >&2
    echo "" >&2
    show_help
    exit 1
    ;;
esac

switch_app() {
  local app="$1"
  local provider="$2"
  echo "🔄 Alternando $app -> '$provider'..."
  python3 "$CCS_PY" switch "$provider" --app "$app"
}

case "$TARGET_APP" in
  codex|codex-app|codex-cli)
    switch_app "codex" "$CODEX_PROV"
    ;;
  claude|claude-cli|cloudcode-cli)
    switch_app "claude" "$CLAUDE_PROV"
    ;;
  claude-desktop|claude-app|cloudcode-app)
    switch_app "claude-desktop" "$CLAUDE_DESKTOP_PROV"
    ;;
  claude-all|cloudcode|cloudcode-all)
    switch_app "claude" "$CLAUDE_PROV"
    switch_app "claude-desktop" "$CLAUDE_DESKTOP_PROV"
    ;;
  gemini|antigravity|antigravity-cli|antigravity-app|agy)
    switch_app "gemini" "$GEMINI_PROV"
    if [[ "$TARGET_APP" == antigravity* || "$TARGET_APP" == "agy" ]]; then
      echo "ℹ️  Nota: O Antigravity IDE (App) e o binário nativo 'agy' usam autenticação Google própria;"
      echo "   o switch acima atualizou o provedor 'gemini' (~/.gemini/.env + alias 'agy=gemini')."
    fi
    ;;
  grok|grokbuild|grok-cli|grok-app)
    switch_app "grokbuild" "$GROK_PROV"
    if [[ "$TARGET_APP" == "grok-app" ]]; then
      echo "ℹ️  Nota: O Grok.app (Desktop) é um cliente web/nativo xAI sem config local; alterado o Grok CLI (grokbuild)."
    fi
    ;;
  opencode)
    switch_app "opencode" "$OPENCODE_PROV"
    ;;
  openclaw)
    switch_app "openclaw" "$OPENCLAW_PROV"
    ;;
  hermes)
    switch_app "hermes" "$HERMES_PROV"
    ;;
  all)
    switch_app "codex" "$CODEX_PROV"
    switch_app "claude" "$CLAUDE_PROV"
    switch_app "claude-desktop" "$CLAUDE_DESKTOP_PROV"
    switch_app "gemini" "$GEMINI_PROV"
    switch_app "grokbuild" "$GROK_PROV"
    ;;
  all-extended)
    switch_app "codex" "$CODEX_PROV"
    switch_app "claude" "$CLAUDE_PROV"
    switch_app "claude-desktop" "$CLAUDE_DESKTOP_PROV"
    switch_app "gemini" "$GEMINI_PROV"
    switch_app "grokbuild" "$GROK_PROV"
    switch_app "opencode" "$OPENCODE_PROV"
    switch_app "openclaw" "$OPENCLAW_PROV"
    switch_app "hermes" "$HERMES_PROV"
    ;;
  *)
    echo "❌ Aplicação inválida: '$TARGET_APP'." >&2
    show_help
    exit 1
    ;;
esac

echo ""
echo "✅ Troca concluída com sucesso ($MODE)! Estado atualizado:"
python3 "$CCS_PY" current
