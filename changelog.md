## Mouse Atlas 0.2.10-alpha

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
