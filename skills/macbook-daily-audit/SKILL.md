---
name: macbook-daily-audit
description: Audita MacBooks em modo somente leitura e entrega, em português, um Health Score de 0 a 100, achados de armazenamento, memória, CPU, temperatura e bateria, e um plano de limpeza agrupado por risco. Use para checagens de saúde, lentidão, aquecimento ou falta de espaço no macOS.
---

# MacBook Daily Care

**DIAGNOSTICAR → RELATAR → PROPOR → PARAR E AGUARDAR APROVAÇÃO.**

Esta skill coleta evidências locais e apresenta o relatório no chat. Execute apenas as consultas abaixo, sem privilégios elevados, rede, gravações, arquivos temporários, alterações de permissões ou acesso a conteúdos pessoais. É proibido alterar, limpar, apagar, mover, instalar, desinstalar, atualizar, reiniciar, encerrar processos, modificar configurações, iniciar backups ou reparar qualquer coisa. A proibição vale para todos os grupos, para `dry-run` de ferramentas de manutenção e mesmo após aprovação.

## Descobrir ferramentas e skills

1. Confirme o macOS com `/usr/bin/uname -s`. Em outro sistema, ou sem acesso ao Mac alvo, registre a limitação e entregue o modelo com cobertura zero. Verifique a disponibilidade dos binários nativos e use o `man` local para confirmar as opções na versão instalada quando necessário.
2. Em MacOS-Use, reconheça `macos-diagnostics`, `.agents/skills/macos-diagnostics/scripts/system_audit.sh` e o plugin MacBook Daily Care pelos nomes no catálogo local já disponível no contexto. São referências de descoberta para quem mantém a skill. Durante a auditoria, dispense o grafo, gerenciadores de skills e scripts externos. Use diretamente as consultas nativas listadas abaixo, inclusive em outros repositórios.
3. Durante a auditoria, faça a descoberta local. Ignore módulos de limpeza, sincronização, agendamento e telemetria. Caso uma consulta nativa esteja indisponível, use o fallback indicado ou registre `Não verificado` com o motivo. Mantenha saída bruta local e fora do relatório. Omita usuário, hostname, números de série, UUIDs, argumentos de processos e nomes de documentos.

## Diagnosticar

Priorize saídas tipadas em plist e APIs nativas. Leia o plist em memória ou extraia apenas os campos necessários com `/usr/bin/plutil -extract` usando `-o -` quando suportado. Para ferramentas com saída textual, fixe `LC_ALL=C`, leia apenas os campos documentados e confirme formato, unidades, status de saída e mensagens de erro. Limite cada coleta a 20 segundos quando o executor permitir, use amostras finitas e registre falhas ou leituras parciais. Comece pelas métricas de saúde e faça o inventário de limpeza em seguida, para que a medição de diretórios não afete a amostra de CPU.

| Área | Consultas e interpretação |
| --- | --- |
| Identificação | `/usr/bin/sw_vers -productVersion` e `/usr/sbin/sysctl -n hw.model`. Use `/bin/date '+%Y-%m-%d %H:%M:%S %Z'` para datar a observação. |
| Armazenamento | `/usr/sbin/diskutil info -plist /System/Volumes/Data`. Use capacidade e espaço livre em bytes do **mesmo contêiner** se ambos estiverem explícitos e forem coerentes. Calcule `100 × (1 − livre/capacidade)`. Caso contrário, use `/bin/df -kP /System/Volumes/Data` com o percentual `Capacity` e o campo `Available` em KiB da mesma linha. Use `/` nos dois comandos se o volume Data não existir. Identifique a fonte, diferencie espaço livre de purgável e nunca some volumes do mesmo contêiner. |
| Memória | `/usr/bin/memory_pressure -Q` para o percentual informado em `System-wide memory free percentage`. Use essa medida como indicador operacional de folga, separada do estado de pressão do Monitor de Atividade. `/usr/bin/vm_stat` e `/usr/sbin/sysctl -n vm.swapusage` dão contexto quando disponíveis. Use o tamanho de página informado e distinga contadores acumulados de taxas. Swap em uso, isoladamente, não comprova pressão. |
| CPU | `/usr/bin/top -l 3 -s 2 -n 5 -o cpu -stats pid,command,cpu`. Descarte a primeira amostra e calcule a carga agregada como `100 − idle` em cada uma das duas seguintes. Use o menor valor para avaliar carga sustentada nessa janela curta. Se só uma amostra for válida, informe-a como instantânea e deixe a área sem nota. Identifique processos pelo nome curto somente quando ajudarem a explicar o achado. |
| Estado térmico | `/usr/bin/osascript -l JavaScript -e 'ObjC.import("Foundation"); Number($.NSProcessInfo.processInfo.thermalState)'`. A leitura de `ProcessInfo.thermalState` retorna `0` nominal, `1` levemente elevado, `2` elevado ou `3` crítico. Se indisponível, `/usr/bin/pmset -g therm` pode fornecer contexto. Ausência de avisos no fallback não confirma um estado nominal e não pontua. |
| Bateria | `/usr/sbin/system_profiler -xml -timeout 12 SPPowerDataType`. Na seção `sppower_battery_health_info`, leia os campos de condição (`sppower_battery_health`), capacidade máxima (`sppower_battery_health_maximum_capacity`) e ciclos (`sppower_battery_cycle_count`) quando presentes. Traduza condições reconhecidas, como `Good` para `Normal` e `Service Recommended` para `Manutenção recomendada`. Trate estados desconhecidos como não verificados. `/usr/bin/pmset -g batt` é fallback para fonte de energia e carga atual. Informe a carga atual separadamente. Compare ciclos com o limite oficial do modelo somente quando o modelo e o limite estiverem confirmados. Quando houver evidência explícita de que o equipamento não tem bateria interna, marque `Não aplicável`. |

Para mapear limpeza, comece por subdiretórios específicos e identificáveis de `~/Library/Caches` e `~/Library/Logs`. Considere `~/Downloads`, `~/.Trash` ou `~/Library/Application Support/MobileSync/Backup` somente se relevantes ao espaço ou solicitados. Meça um caminho local confirmado por vez com `/usr/bin/du -P -x -s -k "$caminho"`, com caminho absoluto, sem expansão de glob e sem seguir links. Use somente metadados. Pule áreas cujo caráter local não for verificável, File Provider, iCloud, volumes externos, outros usuários e varreduras do disco inteiro. Se uma leitura estiver incompleta, informe `Parcial` ou `Não medido`, mesmo que `du` tenha retornado um subtotal. A medida é espaço alocado observado. Clones, snapshots e blocos compartilhados impedem inferir quanto será liberado. Nenhuma categoria é descartável só pelo nome.

## Relatar e pontuar

Pontue armazenamento (30), memória (25), CPU (15), térmica (15) e bateria (15). Para cada área, use o pior critério confirmado na tabela. Os limites são critérios de triagem da skill. Multiplique o peso por `1` (normal), `0,75` (baixo), `0,5` (moderado), `0,25` (alto) ou `0` (crítico). Conte apenas áreas com evidência suficiente para classificação, inclusive se o diagnóstico parcial já comprovar o pior estado da área. Em bateria, exija a condição ou a capacidade máxima para classificar. Com somente um dos dois campos, identifique o critério usado e registre o campo ausente nas limitações.

| Área | Crítico | Alto | Moderado | Baixo |
| --- | --- | --- | --- | --- |
| Armazenamento | Uso ≥98% ou livre <5 GiB | Uso ≥95% ou livre <10 GiB | Uso ≥90% ou livre <20 GiB | Uso ≥85% |
| Memória | — | Folga <10% | Folga <20% | Folga <30% |
| CPU | — | Carga ≥95% | Carga ≥85% | Carga ≥75% |
| Estado térmico | Crítico | Elevado | — | Levemente elevado |
| Bateria | — | Manutenção recomendada ou capacidade máxima <80% | Capacidade máxima <85% ou limite oficial de ciclos atingido | Capacidade máxima <90% |

Quando uma medida válida não atingir um limiar, classifique-a como `Normal`. Trate desconhecidos como `Não verificado`, nunca como nota zero ou condição normal. Calcule `Health Score = arredondar(100 × pontos obtidos / pesos verificados)` e `cobertura = arredondar(100 × pesos verificados / pesos aplicáveis)`. Exclua áreas não aplicáveis do denominador de cobertura. Rotule a nota como `provisória` abaixo de 100% de cobertura. Se nenhum peso foi verificado, use `Indeterminado (escala 0 a 100)` e `Cobertura 0%`. Ordene os achados por `Crítica → Alta → Moderada → Baixa`, desempate pelo impacto imediato e indique medida, fonte e consequência. Dados insuficientes vão para as limitações. Um pico isolado, uma pasta grande ou um erro de permissão não é por si só um defeito.

## Propor e encerrar

- **Grupo A · Baixo risco** para revisão de cache comprovadamente regenerável ou logs antigos de um app identificado. Explique o impacto esperado e qualquer condição, como perda de histórico de diagnóstico ou reconstrução de cache.
- **Grupo B · Risco moderado** para arquivos pessoais, Lixeira ou dados de ferramentas com custo de reconstrução relevante. Proponha revisão item a item e verificação prévia de cópia ou origem.
- **Grupo C · Sensível** para backups, snapshots, dados sincronizados, sistemas e locais protegidos ou de procedência desconhecida. Proponha a confirmação de retenção, do responsável ou de uma fonte oficial. Descreva apenas a validação necessária, sem prescrever remoção.

Use sempre as seções abaixo, em português do Brasil e na ordem indicada. Preencha valores observados e use `Nenhum item identificado` em grupos vazios. Relacione cada ação do plano a um achado ou item inventariado e evite duplicar itens em grupos distintos. Onde tamanho não se aplica, use `Não aplicável`.

```markdown
# Auditoria diária do MacBook

**Data e hora** … | **Modelo** … | **macOS** …

**Índice de saúde (Health Score)** NN/100 | **Cobertura** NN% | **Status** completo, provisório ou indeterminado

## Diagnóstico

| Área | Medida e fonte | Classificação |
| --- | --- | --- |
| Armazenamento, memória, CPU, estado térmico e bateria, cada um em sua própria linha | … | … |

## Problemas por severidade

1. **[Severidade] Achado** — evidência, fonte e impacto.

## Recomendações de limpeza

| ID | Localização | Tamanho observado | Risco | Recomendação e pré-condição |
| --- | --- | --- | --- | --- |
| … | … | … | Baixo, moderado ou sensível | … |

## Plano por risco

### Grupo A · Baixo risco

- …

### Grupo B · Risco moderado

- …

### Grupo C · Sensível

- …

## Limitações

- …

**Status final** Auditoria concluída. Aguardo a indicação dos IDs e do escopo de qualquer aprovação para um fluxo separado. Nenhuma alteração foi executada.
```

Se faltarem evidências, ajuste para `Auditoria parcial` ou `Auditoria não realizada` na última linha. Para ausência de achados, indique `Nenhum problema confirmado nas áreas verificadas`. Numere as propostas como `A1`, `B1` e `C1` conforme o grupo, inclusive no plano quando não houver linha correspondente na tabela de limpeza. Se o plano estiver vazio, indique `Nenhuma ação proposta` na última linha. Na etapa final, encerre o turno e aguarde. Uma aprovação explícita posterior identifica itens e escopo para outro fluxo. Dentro desta skill, apenas registre a decisão ou responda a dúvidas sobre o relatório. Silêncio, aprovação genérica e autorização antecipada não mudam esse limite. Não execute ferramentas após apresentar o relatório final.

Referências de interpretação para consulta fora da auditoria. [Pressão de memória](https://support.apple.com/pt-br/guide/activity-monitor/actmntr1004/mac), [estado térmico](https://developer.apple.com/documentation/foundation/processinfo/thermalstate-swift.enum), [condição da bateria](https://support.apple.com/pt-br/guide/mac-help/mh20865/mac), [ciclos por modelo](https://support.apple.com/pt-br/102888) e [snapshots locais](https://support.apple.com/pt-br/102154).
