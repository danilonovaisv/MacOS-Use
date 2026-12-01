# Prompt para Agent IDE do Antigravity: Auditar WiFi e Configurar Aplicativos de Startup

## Contexto
Auditar configurações de WiFi no macOS para preferenciar o sinal da rede principal em vez de repetidores, e configurar aplicativos que devem abrir na inicialização do MacBook Pro para que iniciem em segundo plano mantendo funcionalidade completa.

## Tarefas

### 1. Auditar Configurações de WiFi
- Verificar configurações de rede preferenciais no macOS
- Identificar quais redes são principais vs repetidores/extensores
- Configurar o sistema para preferenciar automaticamente o sinal da rede principal
- Documentar o sinal WiFi mais forte disponível e priorizar sua conexão

### 2. Configurar Aplicativos de Startup para Background
- Aplicativos a analisar/ajustar:
  - **CC Switch.app** - Alternador de conexões, deve permanecer funcional em background
  - **Docker.app** - Containers Docker, deve permanecer funcional em background
  - **FreeLLMAPI.app** - API de LLM, deve permanecer funcional em background
  - **Keychain Access.app** - Deve abrir sem solicitar senha (usuário digita senha no início da sessão)
  - **Obsidian.app** - Deve atualizar "mother-brain" dos projetos cadastrados ao iniciar a sessão

- Para cada aplicativo: configurar launchagents/launchitems para modo background
- Verificar Info.plist ou configurações de inicialização de cada app
- Garantir que notificações e funcionalidades críticas continuem funcionando

### 3. Verificar Configuração de Tokens
- Confirmar que: Claude Code Desktop e CLI, Antigravity Desktop e CLI, Codex Desktop e CLI
- Estão todos configurados para utilizar os tokens salvos no Keychain Access
- Verificar se não há conflitos de autenticação entre as contas

### 4. Atualizar Mother-brain do Obsidian
- Verificar se Obsidian atualiza o index/mother-brain dos projetos cadastrados ao iniciar a sessão
- Caso necessário, configurar script de inicialização ou hook do Obsidian
- Mapear projetos cadastrados e garantir que o graphify-out/ graph.json seja regenerado

## Critérios de Sucesso
- WiFi conecta automaticamente na rede principal mais forte
- Todos os 5 aplicativos abrem funcionais após login, operando em background
- Keychain Access não pede senha na inicialização
- Todos os tokens dos agentes IDE estão sincronizados e funcionais
- Obsidian mother-brain está atualizada com projetos registrados

## Formato da Saída
Gerar um relatório estruturado com:
1. Configurações WiFi atuais e recomendações
2. Status de cada aplicativo (já configurado / precisa de ajuste)
3. Comandos ou passos necessários para cada configuração
4. Scripts de verificação ou automação sugeridos