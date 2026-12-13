# Harness do Mouse Atlas

Registro de trabalho do projeto. Este documento fica no repositório, fora das releases de uso; só entra em release de backup.

## Regras combinadas

- Ideias e discordâncias são bem-vindas, desde que acompanhadas de argumentos.
- Qualquer alteração precisa da aprovação de Anderson antes da execução.
- Registrar o que funciona e o que não funciona para orientar tentativas futuras.
- Testes locais no PC de Anderson são enviados como comandos exatos de PowerShell; comandos compostos são separados por `;`.
- Documentos do harness não entram nas releases de uso, apenas na release de backup.

## Tentativas

### 2026-12-11 — Movimento com aceleração por repetição

Problema: o passo fixo de 10 px preserva precisão, mas exige comandos demais para atravessar áreas grandes da tela.

Hipótese aprovada por Anderson: manter 10 px no início, acelerar para 20, 40 e no máximo 80 px ao repetir a mesma direção rapidamente, e voltar para 10 px após pausa ou mudança de direção. A alternativa de criar um atalho separado para passo grande foi descartada nesta tentativa para não exigir outro comando nem ocupar uma tecla.

Implementação: versão 0.2.5 validada por Anderson e enviada à `main` no commit `76950da`, com aprovação dele. Release preparada como prévia `v0.2.5-alpha`.

Resultado automatizado: 4 testes de movimento aprovados, cobrindo aceleração em estágios, pausa, mudança de direção e diagonal. Build do pacote 0.2.5 concluído e conteúdo conferido sem documentos do harness nem testes.
Resultado no NVDA real: funcionou. Anderson relatou em 11/12/2026 que ficou mais responsivo e bem mais eficiente para uso diário.

### 2026-12-11 — Busca local de 400 px

Problema relatado por Anderson: `NVDA+Numpad Decimal` geralmente não encontrava o que estava perto do ponteiro e travava o addon e quase o PC. A implementação anterior varria sincronicamente até 2.000 objetos da janela de referência, em profundidade, incluindo galhos irrelevantes e omitindo papéis como campo editável e combobox.

Hipótese aprovada por Anderson: ele quer saber o que está perto do ponteiro, não mapear a tela inteira. A busca passa a usar raio de 400 px, partir do objeto sob o mouse e da janela em primeiro plano, podar galhos invisíveis/fora da tela ou fora do raio, avançar em fatias curtas e ser cancelável por repetição do comando ou movimento do ponteiro. Limites de tempo/objetos devem produzir aviso de resultado possivelmente incompleto, nunca travamento silencioso.

Implementação local: versão 0.2.6 para validação de Anderson no NVDA real; sem commit ou release nesta etapa. Busca da tela inteira em outra tecla ficou como ideia separada, ainda sem tecla confirmada.

Resultado automatizado: 9 testes aprovados no total, incluindo 5 da busca local (raio, campo editável/combobox, ausência dentro do raio, fatiamento, cancelamento e limite parcial) e 4 do movimento.
Resultado no NVDA real: reprovado por Anderson em 11/12/2026. Na área de trabalho, no Mudlet e no Audacity, praticamente só detectava elemento se o ponteiro já estivesse em cima dele; leu a barra de tarefas porque ele parou sobre os ícones. Hipótese do fracasso: o corte após 25 irmãos distantes/invisíveis abandonava fileiras longas antes do alvo, e a travessia por pai/irmão a partir de cada nó queimava orçamento em áreas irrelevantes. Os testes sintéticos não reproduziram árvores reais.

### 2026-12-11 — Correção da busca local com raio de 800 px

Anderson aprovou a correção e pediu raio maior. Tentativa 0.2.7 aprovada por Anderson para commit e release após validação: raio de 800 px; raízes do objeto sob o mouse, da janela em primeiro plano e do foco; descida estruturada apenas por filhos de contêineres relevantes; sem corte de irmãos distantes; deduplicação mais estável; fatias curtas e cancelamento preservados. Resultado automatizado: 10 testes aprovados, incluindo regressão com 60 irmãos distantes antes do alvo perto. Resultado no NVDA real: funcionou; Anderson relatou em 11/12/2026 mais uma alteração bem-sucedida. Anderson aprovou commit direto na `main` e pré-release `v0.2.7-alpha`.


### 2026-12-12 — Busca ampla na janela do foco e busca curta de 600 px

Anderson aprovou com ajustes: reduzir a busca curta de 800 para 600 px, para ela não disputar o papel da ampla nem cair sempre no mesmo ponto de referência; limitar a busca ampla a uma janela só, com o escopo acompanhando o foco a cada acionamento (foco em outra janela, busca nessa janela), sem trocar de janela no meio de uma busca em andamento.

Verificação técnica prévia: a tabela `vkCodes` do NVDA não tem nome para o VK_ABNT_C2 (0xC2, tecla de ponto do numpad acima do Enter); o nome cai no fallback pelo caractere ".". Por isso a tecla foi implementada por dois caminhos: gesto candidato `NVDA+.` e interceptação da tecla crua VK_ABNT_C2 com o modificador NVDA pressionado no hook de teclas cruas que o addon já usa, com guarda contra disparo duplicado.

Implementação local 0.2.8, sem commit nem release: motor de busca parametrizado por modo (perto: raio 600, 3 s, 4.000 objetos; ampla: sem raio, 10 s, 15.000 objetos, raiz única da janela do foco com fallbacks para janela em primeiro plano e objeto sob o mouse); fatias curtas, cancelamento e aviso de resultado parcial preservados nos dois modos.

Resultado automatizado: 14 testes aprovados, incluindo alvo além de 600 px achado só pela ampla, escopo seguindo o foco para outra janela e tecla crua ABNT C2 com/sem modificador. Validação no NVDA real pendente: Anderson precisa confirmar se a tecla de ponto dispara a busca ampla no teclado ABNT2 dele e se 600 px ficou bom na busca curta.

### 2026-12-12 — 0.2.8 reprovada no ambiente real; redesenho aprovado (0.2.9)

Validação de Anderson da 0.2.8: curta e ampla ancoradas no ponteiro tendem ao mesmo ponto quando o mouse já está sobre algo — servem para saber se ele está sobre/perto de algo, não para mapear o entorno. Ele também relatou a orientação como equivocada (“à esquerda” sem o objeto estar achável na extrema esquerda). Diagnóstico registrado: o sinal da conta estava certo, mas distância/direção eram medidas até o ponto mais próximo da borda do retângulo acessível; contêineres gigantes e objetos de outra superfície venciam e “mentiam” a direção com o retângulo.

Redesenho aprovado por Anderson e implementado localmente como 0.2.9, sem commit nem release: (1) `NVDA+Numpad 5` anuncia coordenadas e o que está sob o ponteiro; (2) buscas ancoradas no foco do teclado (curta 600 px ao redor do foco; ampla na janela do foco), excluindo o próprio foco e contêineres que contêm o centro do foco dos candidatos, com fallback anunciado para o ponteiro quando o foco não tem localização; (3) distância de borda a borda entre retângulos e direção afirmada por eixo só quando há separação real nesse eixo (centros só como fallback). A direção por centros sem zona morta foi rejeitada nos testes por gerar “abaixo” espúrio com 10 px de deslocamento — não reintroduzir.

Resultado automatizado: 17 testes aprovados, incluindo âncora no foco com ponteiro longe, foco não reportado a si mesmo, escopo amplo seguindo o foco, tecla crua ABNT C2 e Numpad 5 com/sem objeto. Validação no NVDA real pendente.

### 2026-12-12 — Validação em tempo real da 0.2.9 no desktop e correção 0.2.10

Teste ao vivo com Anderson no desktop: Numpad 5 identificou objetos sob o ponteiro corretamente (lista do Desktop em área vazia; ícones ao passar por eles). A busca ampla a partir do ícone focado Time Break Chronicles (412, 455) anunciou AXE DESCENT “a cerca de 1 pixel, à esquerda”; a posição real do AXE, medida com o próprio Numpad 5, é (337, 455) — mesma linha, centro a 75 px. Direção certa; distância errada por medir borda a borda entre células de grade que se encostam. A curta a partir da lista do desktop (Win+M, sem ícone focado) queimou o limite sem achar nada — caso âncora-contêiner registrado, sem correção nesta fatia.

Também foi descartada com dados a hipótese de que o objeto sob o mouse não acompanha o movimento do addon: caminhando só com o addon de (337, 455), o Numpad 5 leu AXE em 337, AXE em 397 e Time Break em 457 (células de ícone têm mais de 100 px de largura, por isso a leitura “demora” a trocar). A impressão de que era preciso puxar o mouse pelo NVDA antes vinha de partidas em área vazia e do teleporte do roteamento cair exatamente sobre o ícone.

Correção aprovada por Anderson e implementada localmente como 0.2.10, sem commit nem release: candidatos com papel de item de lista têm distância (raio, ordenação e anúncio) medida de centro a centro; demais controles seguem borda a borda. 18 testes aprovados, incluindo a réplica do caso real (células encostadas, centros a 75 px → “75 pixels to the left”). Validação no NVDA real pendente.

### 2026-12-13 — Mapa falado de até 5 resultados (0.2.11)

Da análise pós-0.2.10, a maior lacuna era a busca devolver um único controle. Anderson vetou reuso contextual de tecla (mesma tecla com significado por estado dispara a função errada quando se queria outra — regra registrada: uma tecla, uma função, sempre) e também não há tecla livre no numpad sem roubar comando do NVDA ou usar acorde rejeitado. Solução escolhida por ele: mapa falado — cada busca anuncia os até 5 controles mais próximos ao redor do foco, em ordem, com nome, tipo, distância e direção; teto de 5 definido por Anderson.

Implementação local 0.2.11, sem commit nem release: a busca coleta os 5 melhores candidatos (mesmas métricas da 0.2.10) e o anúncio final vira a lista; mensagens de nenhum resultado e de limite foram mantidas/adaptadas (“a lista pode estar incompleta”). 19 testes aprovados, incluindo 7 candidatos dentro do raio rendendo exatamente 5 em ordem crescente. Validação no NVDA real pendente.

### 2026-12-13 — Tabela de salto no toque duplo do ponto (0.2.12)

Ideia de Anderson a partir da análise pós-0.2.10: como já existem cliques duplos por tempo no addon, o toque duplo na tecla de ponto (dentro do intervalo de clique duplo do Windows) converte a busca ampla numa tabela de salto — diálogo com lista navegável de até 20 controles; Enter move o ponteiro E o objeto do navegador do NVDA para o centro do controle (ele aprovou o navegador junto), Esc fecha sem saltar. Toque simples inalterado e sem atraso; segundo toque fora da janela, com a busca rodando, continua cancelando. A busca passa a coletar até 20 candidatos (a fala continua usando os 5 primeiros). Se a busca termina dentro da janela, o segundo toque abre a tabela a partir dos resultados guardados. Se o diálogo falhar ao abrir, cai para o mapa falado. Incidente de processo registrado: uma edição por script com fatia de texto vazada corrompeu o arquivo principal; a recuperação foi extrair o `mouseAtlas.py` do pacote 0.2.11 guardado localmente (o .nvda-addon guarda o código-fonte) — lição: conferir âncoras únicas antes de substituir e nunca usar `str.replace` com padrão possivelmente vazio.

Implementação local 0.2.12, sem commit nem release: 27 testes aprovados, incluindo toque duplo com a busca rodando abrindo a tabela ao terminar, toque duplo após o término abrindo dos resultados guardados, segundo toque tardio cancelando e o salto movendo ponteiro e navegador. O diálogo em si (wx) só se valida no NVDA real. Validação pendente.

### 2026-12-13 — Sessão incremental (0.2.13) substitui a tabela da 0.2.12

A 0.2.12 foi reprovada no ambiente real: gerar a tabela a partir da busca ampla travou feio o NVDA de Anderson. Anderson redesenhou: as buscas viram uma sessão de exploração incremental — a curta (Decimal) guarda resultados e a fronteira onde o raio de 600 px podou a árvore (capturada nos dois pontos de poda: objeto além do raio e nó de cursor além do raio); a ampla (ponto, toque simples) continua a sessão da fronteira com os mesmos conjuntos de visitados/resultados/fila, sem revarrer; se a sessão já expandiu tudo, reanuncia o mapa guardado; o toque duplo no ponto só consulta os resultados guardados e abre a tabela, sem disparar busca. Sessão é ancorada na identidade do foco e morre quando o foco muda; Decimal sempre abre sessão nova. Correção acompanhante do travamento: intervalo entre fatias de busca subiu de 10 ms para 50 ms (as fatias emendadas sufocavam a fila do NVDA em árvores grandes). A tabela em si (diálogo wx, salto com ponteiro + navegador) fica da 0.2.12.

Implementação local 0.2.13, sem commit nem release: 35 testes aprovados, incluindo continuação da fronteira achando controle inalcançável pela curta, resultados acumulados entre as buscas, tabela no toque duplo durante a continuação, sessão expandida reanunciando sem buscar e sessão morrendo com a troca de foco. Validação no NVDA real pendente — em especial se o travamento sumiu.

### 2026-12-13 — Diálogo da tabela reprovado; menu popup nativo (0.2.14)

Na validação real da 0.2.13, a sessão incremental passou de novo (curta → continuação, sem travar), mas o toque duplo “desativou” o NVDA: a tabela nem chegou a abrir, o NVDA parou de falar e Anderson resgatou com o Narrador. Sem log, o ponto exato do enforcamento do diálogo wx montado à mão não foi provado; a peça foi substituída por menu popup nativo (`gui.mainFrame.PopupMenu`, sem posição explícita = abre no ponteiro), padrão de primeira classe no NVDA: anunciado por ele, setas navegam, Enter escolhe, Esc fecha sem limbo. Se o menu falhar ao abrir, cai para o mapa falado. Lição: em addon de NVDA, interface de escolha é menu nativo ou nada — diálogo modal customizado é risco de deixar o usuário sem leitor de tela.

Implementação local 0.2.14, sem commit nem release: 35 testes aprovados (a lógica de sessão/salto não mudou; o menu em si só se valida no NVDA real). Validação pendente.

### 2026-12-13 — Tabela removida por decisão de Anderson (0.2.15)

A 0.2.14 também desligou o NVDA na validação real (menu popup nativo, mesmo desfecho do diálogo). Anderson decidiu: manter só as buscas curta e ampla e deixar a tabela pra lá. Removidos: toque duplo no ponto, `_openJumpTable`, `_jumpToObject`, o salto e a coleta de 20 candidatos (volta a 5, o tamanho do mapa falado). Ficam o mapa falado (0.2.11) e a sessão incremental (0.2.13), ambos validados. Lição reforçada: neste addon, qualquer sobreposição gráfica disparada pelo acionamento das buscas se mostrou capaz de derrubar o leitor de tela do usuário — funcionalidade futura que precise de interface deve nascer fora do caminho das buscas e ser tratada como suspeita até prova em contrário no ambiente real.

Implementação local 0.2.15, sem commit nem release: 26 testes aprovados. Validação no NVDA real pendente (esperado: comportamento idêntico ao da 0.2.13 nas buscas, sem nada de tabela).
