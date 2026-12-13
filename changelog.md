## Mouse Atlas 0.2.15-alpha

- A tabela de salto foi removida por decisão do Anderson: as duas tentativas de interface tombaram o NVDA na validação real (o diálogo wx da 0.2.13 nem abriu e deixou o NVDA mudo, resgatado com o Narrador; o menu popup nativo da 0.2.14 desligou o NVDA outra vez). Ficam só as buscas curta e ampla com o mapa falado e a sessão incremental — o toque duplo no ponto, o menu/diálogo e o salto deixam de existir; apertar o ponto com uma busca rodando volta a ser simplesmente cancelar.
- A tabela de salto vira um menu popup nativo do wx: na validação real da 0.2.13, o diálogo modal montado à mão nem chegou a abrir — o NVDA parou de falar e precisou ser resgatado com o Narrador. Menu é anunciado e navegado pelo próprio NVDA, fecha com Esc sem prender ninguém e abre na posição do ponteiro. O restante da 0.2.13 não muda.
- Sessão de exploração incremental (desenho do Anderson após a 0.2.12 travar o NVDA ao gerar a tabela a partir de uma mega busca): a busca curta guarda resultados e a fronteira onde o raio de 600 pixels cortou a árvore; a busca ampla continua a mesma sessão a partir dessa fronteira, sem revarrer o que a curta já andou; o toque duplo no ponto não dispara busca nenhuma — só abre a tabela com os resultados já guardados. A sessão morre quando o foco muda. As fatias de busca também ganharam respiro real (50 ms) entre uma e outra, para a fila do NVDA nunca ficar sufocada.
- Tabela de salto: apertar a tecla de ponto duas vezes rápido (dentro do tempo de clique duplo do Windows) transforma o resultado da busca ampla numa tabela navegável com até 20 controles; Enter move o ponteiro e o navegador do NVDA para o centro do controle escolhido, e Esc fecha sem saltar. O segundo toque fora da janela continua cancelando a busca, e o toque simples não muda.
- Mapa falado: as buscas passam a anunciar os até 5 controles mais próximos ao redor do foco (nome, tipo, distância e direção de cada um, em ordem), em vez de apenas o mais próximo — sem nenhum comando novo, uma tecla continua sendo uma função.
- Redesenha as buscas: elas deixam de girar em torno do ponteiro e passam a mapear o que há em volta do foco do teclado. A busca curta cobre 600 pixels ao redor do foco; a busca ampla, na tecla de ponto do numpad ABNT2 (acima do Enter), cobre a janela inteira do foco, sem limite de raio. O objeto focado e os contêineres que o contêm não são reportados como resultado.
- Corrige a orientação: direção e distância passam a ser medidas entre retângulos em relação ao foco (distância de borda a borda; direção só é afirmada num eixo quando os retângulos estão separados nesse eixo), em vez de apontar para a borda mais próxima de retângulos gigantes.
- `NVDA+Numpad 5` agora anuncia, além das coordenadas, o que está sob o ponteiro (nome e tipo do objeto, ou que não há objeto identificado).
- Itens de grade/lista (ícones do desktop, itens de lista) passam a ter a distância medida de centro a centro: as células vizinhas se encostam com ~1 px de folga, e a distância de borda a borda anunciava "1 pixel" para um ícone a 75 px de distância real.
- As buscas continuam em fatias curtas e canceláveis; se o foco não tiver localização utilizável, a âncora cai para o ponteiro e o anúncio inicial avisa.

Prévia de desenvolvimento validada no NVDA real. O pacote continua declarando NVDA 2026.3.2 como mínimo e última versão testada.

## Mouse Atlas 0.2.5-alpha

- Adiciona aceleração ao repetir rapidamente a mesma direção: o passo começa em 10 pixels por eixo e sobe para 20, 40 e no máximo 80 pixels.
- Pausar ou mudar de direção restaura o passo preciso de 10 pixels.
- Mantém os atalhos, cliques, janela de referência e anúncios existentes.

Prévia de desenvolvimento validada no NVDA real. O pacote continua declarando NVDA 2026.3.2 como mínimo e última versão testada.

## Mouse Atlas 0.2.4-alpha

- Corrige o anúncio de um clique esquerdo simples para dizer apenas “Clique esquerdo”, sem “pressionado”.
- Mantém o anúncio de clique esquerdo duplo quando detectado.
- Inclui a mesma correção na fala em inglês.

Prévia de desenvolvimento. A alteração é textual; o fluxo e os eventos de mouse não foram modificados. O pacote continua declarando NVDA 2026.3.2 como mínimo e última versão testada.
