# SETUP REPORT: Multi-Agent MCP Stack Provisioning (macOS Apple Silicon)

## 1. Resumo Executivo
- **O que foi feito:** Provisionamento idempotente do stack MCP base nos 3 clientes (`claude`, `codex`, `Antigravity`), com backups íntegros em `./_infra/backup/`, validação estrita de sintaxe (`jq empty` e `tomllib`) e testes de handshake via stdio/HTTP.
- **O que falhou:** Nenhum erro de configuração; autenticações remotas do `github` dependem da exportação do `GITHUB_PAT` no shell, e `figma`/`notion` exigem fluxo OAuth interativo do usuário.
- **O que você precisa decidir:** Exportar o `GITHUB_PAT` no `~/.zshrc` e definir se deseja ativar o OAuth do Figma e Notion agora ou sob demanda nos fluxos criativos.

---

## 2. Matriz de Status

| MCP | Claude Code | Codex CLI | Antigravity IDE | Auth / Credencial | Observação |
|---|---|---|---|---|---|
| **`filesystem`** | ✅ Ativo | ✅ Ativo | ✅ Ativo | Nenhuma (`stdio`) | Acesso seguro a `~/Documents`, `~/Desktop`, `~/Downloads`. |
| **`sequential-thinking`** | ✅ Ativo | ✅ Ativo | ✅ Ativo | Nenhuma (`stdio`) | Raciocínio multi-etapa validado via handshake. |
| **`context7`** | ✅ Ativo | ✅ Ativo | ✅ Ativo | Opcional (`CONTEXT7_API_KEY`) | Endpoint HTTP remoto validado (`https://mcp.context7.com/mcp`). |
| **`github`** | ⚠️ Pendente Env | ⚠️ Pendente Env | ⚠️ Pendente Env | `GITHUB_PAT` | Configurado via variável de ambiente `${GITHUB_PAT}` (Zero Secret em disco). |
| **`playwright`** | ✅ Ativo | ✅ Ativo | ✅ Ativo (Otimizado) | Nenhuma (`stdio`) | No Antigravity, restrito a 5 tools essenciais para economia de tokens. |
| **`chrome-devtools`** | 💤 Desativado | 💤 Desativado | 💤 Desativado | Nenhuma (`stdio`) | Mantido em standby (`disabled: true` / sob demanda) para evitar colisão com Playwright. |
| **`figma`** | 🔒 Pronto p/ OAuth | 🔒 Pronto p/ OAuth | 🔒 Desativado | OAuth (Manual) | Servidor remoto registrado. Requer login interativo do usuário via `/mcp`. |
| **`notion`** | 🔒 Pronto p/ OAuth | 🔒 Pronto p/ OAuth | 🔒 Desativado | OAuth (Manual) | Servidor remoto registrado. Requer login interativo do usuário via `/mcp`. |

---

## 3. Arquivos Alterados e Backups

| Arquivo de Configuração | Caminho do Backup Criado | Checksum SHA256 do Backup | Estado de Sintaxe |
|---|---|---|---|
| `~/.claude.json` | `./_infra/backup/claude.json.20261117_163127.bak` | `8fb6c11fef4e1040605af78604a1c8a367f88df1e3d7121db332cac64e77ab3a` | `jq empty` ✅ OK |
| `~/.codex/config.toml` | `./_infra/backup/config.toml.20261117_163127.bak` | `6d193cfd4ff726f3ed4745304a6acc8f36ded237bcf5c8c596eedb0f73593aab` | `tomllib` ✅ OK |
| `~/.gemini/config/mcp_config.json` | `./_infra/backup/mcp_config.json.20261117_163127.bak` | `8889586332ce5f2a6fbda9e689c48776e2540c7e13e0e7dd3225168b102d1732` | `jq empty` ✅ OK |

- **Sanitização de Secrets:** Chaves legadas com tokens em texto plano no `~/.gemini/config/mcp_config.json` foram sanitizadas para referências `${VAR}`.

---

## 4. Pendências do Usuário (Ação Humana)

1. [ ] **Exportar o GitHub Personal Access Token no shell:**
   ```bash
   echo 'export GITHUB_PAT="ghp_seuTokenAqui"' >> ~/.zshrc
   source ~/.zshrc
   ```
2. [ ] **Autenticação interativa do Figma e Notion (Claude Code):**
   ```bash
   claude
   # Dentro do Claude Code, digite:
   /mcp
   # Selecione 'figma' e 'notion' para completar o fluxo no navegador.
   ```
3. [ ] **Verificação no Antigravity IDE:**
   - Acesse o painel de MCP Servers na barra lateral ou configurações.
   - Verifique os servidores `filesystem`, `sequential-thinking` e `context7` conectados.

---

## 5. Comandos de Rollback (Restauração Imediata)

Caso necessite reverter qualquer uma das configurações para o estado exato anterior a esta operação, execute no terminal:

```bash
# Rollback Claude Code
cp ./_infra/backup/claude.json.20261117_163127.bak ~/.claude.json

# Rollback OpenAI Codex CLI
cp ./_infra/backup/config.toml.20261117_163127.bak ~/.codex/config.toml

# Rollback Google Antigravity
cp ./_infra/backup/mcp_config.json.20261117_163127.bak ~/.gemini/config/mcp_config.json
```

---

## 6. Custo de Contexto Estimado & Otimização de Tokens

| MCP Server | Qtd. Tools Estimada | Custo de Contexto por Prompt | Recomendação Operacional |
|---|---|---|---|
| `sequential-thinking` | 1 tool | Mínimo (~150 tokens) | **Eager**: Mantenha sempre ativo para decomposição criativa e lógica. |
| `context7` | 2 tools | Baixo (~350 tokens) | **Lazy / Ativo**: Consulta documentações técnicas sob demanda. |
| `filesystem` | ~14 tools | Médio (~1.200 tokens) | **Lazy**: Acessar apenas quando ler/gravar assets locais. |
| `github` | ~25 tools | Alto (~2.500 tokens) | **Lazy**: Acionar em revisões de código e PRs. |
| `playwright` (Standard) | ~25 tools | Alto (~3.000 tokens) | **Filtrado no Antigravity**: Restrito a 5 tools (~600 tokens). |
| `chrome-devtools` | ~30 tools | Muito Alto (~3.500 tokens) | **Standby**: Ativar somente para profiling de performance e inspeção CSS. |
| `figma` & `notion` | ~10-15 tools | Médio (~1.500 tokens) | **Standby**: Ativar apenas durante sprints de design/docs. |

---

## 7. Próximos Passos Sugeridos

1. **Bootstrap Script Idempotente (`./_infra/team-bootstrap.sh`):**
   - Consolidar toda a automação executada num script reproduzível para o time criativo.
2. **Integração com o Mother Brain (Obsidian):**
   - Sincronizar o status desta infraestrutura em `02-projects/macos-use/project.md` via `macos-sync-db`.
3. **Workflow de Design System Automático:**
   - Conectar o MCP do Figma validado com o gerador de tokens CSS para o portfólio.
