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

