# Mouse Atlas

**Mouse Atlas** é um addon em desenvolvimento para NVDA, voltado à exploração acessível da tela por meio do ponteiro do mouse, inclusive em interfaces gráficas que não oferecem texto navegável.

## Direção atual

A pessoa move o ponteiro pela tela usando comandos de teclado e ouve o conteúdo e as informações de acessibilidade que o NVDA consegue obter nos pontos percorridos. A navegação não depende de texto nem de alguém preparar um mapa de coordenadas.

Comandos experimentais do protótipo:

- `NVDA+Alt+Numpad 4`: mover o ponteiro para a esquerda;
- `NVDA+Alt+Numpad 6`: mover para a direita;
- `NVDA+Alt+Numpad 8`: mover para cima;
- `NVDA+Alt+Numpad 2`: mover para baixo;
- `NVDA+Alt+Numpad 7`: mover para o noroeste (diagonal para cima e à esquerda);
- `NVDA+Alt+Numpad 9`: mover para o nordeste (diagonal para cima e à direita);
- `NVDA+Alt+Numpad 1`: mover para o sudoeste (diagonal para baixo e à esquerda);
- `NVDA+Alt+Numpad 3`: mover para o sudeste (diagonal para baixo e à direita);
- `NVDA+Alt+Numpad 5`: anunciar a posição atual do ponteiro como coordenadas X e Y.

Os movimentos usam passos provisórios de 10 pixels por eixo; os diagonais deslocam 10 pixels em cada eixo. Cada movimento chama o processamento de mouse do NVDA para consultar o objeto sob o ponteiro e aproveitar os anúncios que o NVDA já faz quando o conteúdo muda. Os resultados dependem do que o aplicativo expõe: uma área gráfica inteira representada como um único objeto pode não revelar seus alvos internos.

O Mouse Atlas não implementa cliques. A ideia é aproveitar os comandos nativos do NVDA para clique esquerdo/direito e para travar/liberar botões ao arrastar.

## Primeiro caso de teste

O Audacity é o primeiro aplicativo de teste, especialmente suas áreas gráficas, como faixas e linha do tempo.

## Protótipo

O arquivo `globalPlugins/mouseAtlas.py` contém o protótipo experimental de navegação direcional. O usuário confirmou que os movimentos cardinais e diagonais funcionam e que o anúncio de coordenadas sob demanda funciona. Uma fala de diagnóstico adicionada temporariamente aos comandos diagonais foi removida para que o addon não anuncie direção e posição a cada movimento; o NVDA continua anunciando conteúdo que muda sob o ponteiro.

### Teste pelo Developer Scratchpad

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e substitua `mouseAtlas.py` pela versão mais recente deste repositório.
3. Use **Recarregar plugins** no menu do NVDA.
4. Use os comandos do numpad para deslocar o ponteiro em todas as direções.
5. Pressione `NVDA+Alt+Numpad 5` quando quiser ouvir as coordenadas X e Y atuais.
6. Observe e relate o que o NVDA anuncia ao atravessar controles, faixas e linha do tempo.

O protótipo não clica nem arrasta por conta própria. O passo de 10 pixels, a captura dos atalhos e o comportamento em telas com múltiplos monitores ainda precisam de validação.

## Configurações nativas do NVDA para testar

As opções da categoria **Mouse** podem melhorar o feedback recebido pelo addon, pois o protótipo aciona o processamento normal de mouse do NVDA:

- **Habilitar rastreamento do mouse**: precisa estar ligado para o NVDA anunciar conteúdo sob o ponteiro.
- **Anunciar o papel do objeto quando o mouse entra nele**: vale testar ligado para ouvir informações como tipo e estado do objeto, além do texto. O que é anunciado depende das informações que o aplicativo expõe.
- **Unidade de texto do rastreamento do mouse**: permite escolher caractere, palavra, linha ou parágrafo. Uma unidade menor pode dar feedback textual mais localizado quando o aplicativo fornece texto; não revela controles que a aplicação não expõe.
- **Reproduzir coordenadas sonoras quando o mouse se move**: orienta pela posição horizontal e vertical na tela; não detecta alvos clicáveis.

Em **Apresentação de objetos**, a opção de anunciar dicas de ferramentas também pode ajudar quando controles mostram tooltips. Essas opções podem melhorar a apresentação do que já é acessível, mas não fazem o NVDA descobrir elementos gráficos que o aplicativo não expõe.

## Próximos pontos a investigar

- Qual combinação de anúncio de papel do objeto e unidade de texto oferece feedback mais útil sem excesso de fala.
- O que o Audacity anuncia ao percorrer diferentes partes da interface, incluindo áreas gráficas.
- Como oferecer feedback útil quando o aplicativo expõe apenas uma região gráfica genérica.
- Como manter previsíveis os limites da tela e a movimentação em múltiplos monitores.

## Referências técnicas

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Guia do usuário do NVDA: configurações de Mouse](https://download.nvaccess.org/documentation/userGuide.html#MouseSettings)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
