# Mouse Atlas

**Mouse Atlas** é um projeto de addon para NVDA que busca tornar a exploração e o uso do mouse mais acessíveis, inclusive em interfaces gráficas que não oferecem texto navegável.

## Direção atual do conceito

A ideia é permitir que a pessoa explore a tela movendo o ponteiro com comandos de teclado e receba informações acessíveis sobre o que existe sob ele. O conceito não deve depender de revisão textual nem de outra pessoa mapeando previamente coordenadas.

A proposta inicial de comandos direcionais é:

- `NVDA+Alt+Numpad 4`: mover o ponteiro para a esquerda;
- `NVDA+Alt+Numpad 6`: mover para a direita;
- `NVDA+Alt+Numpad 8`: mover para cima;
- `NVDA+Alt+Numpad 2`: mover para baixo.

Os passos de movimento e possíveis ajustes de precisão ainda precisam ser definidos. A cada movimento, o addon deve investigar como anunciar de forma útil o objeto ou conteúdo acessível sob o ponteiro, sem repetir informação desnecessariamente. O NVDA já oferece comandos próprios para clique esquerdo e direito e para travar/liberar botões, inclusive para arrastar; a ideia atual é aproveitar esses comandos em vez de duplicá-los.

A fonte de informação preferencial é o que o NVDA consegue obter no ponto atual do mouse — por exemplo, objeto, papel, nome, valor ou texto, quando disponíveis. Se um aplicativo expuser somente uma área gráfica genérica, o addon talvez não consiga identificar alvos desenhados dentro dela. Esse limite e alternativas de exploração precisam ser investigados.

## Primeiro caso de teste

O Audacity foi escolhido como primeiro aplicativo de teste, incluindo áreas gráficas como faixas e linha do tempo. O Bloco de Notas também foi usado para investigar o comportamento da primeira sonda, mas seus resultados não demonstraram coordenadas reais da tela nem localização de controles.

## Experimento preliminar de revisão textual

O arquivo `globalPlugins/mouseAtlas.py` é uma sonda histórica de diagnóstico. Com `NVDA+Alt+Shift+M`, ela anuncia o texto na posição de revisão, os valores retornados por `pointAtStart` e o objeto NVDA associado. Não move o ponteiro nem clica.

Esse experimento **não é a base do conceito atual**: depende de texto e não encontrou os controles de configuração do Notepad. Os números anunciados não foram confirmados como coordenadas reais utilizáveis do mouse. No Audacity, a sonda conseguiu anunciar texto, mas não obteve o ponto nas posições testadas. A investigação deixou claro que a revisão textual, por si só, não resolve a exploração de interfaces gráficas.

Os resultados preliminares relatados no Notepad foram caracteres como `f`, `i` e `c` com valores numéricos associados ao objeto `Editor de texto, DOCUMENT`. Eles devem ser entendidos apenas como observações da sonda textual, não como prova de coordenadas da tela ou de localização de elementos interativos.

## Próximas questões técnicas

1. Como mover o ponteiro em passos direcionais, respeitando os limites da tela e mantendo o movimento previsível.
2. Como consultar e anunciar o objeto acessível sob o ponteiro após cada movimento.
3. Como reduzir ruído na fala sem ocultar mudanças importantes de objeto ou contexto.
4. O que o Audacity e outros aplicativos expõem quando o ponteiro percorre uma área gráfica.
5. Quais opções ainda são úteis quando a aplicação não expõe seus alvos gráficos como objetos acessíveis.

## Estado do projeto

A direção atual está definida conceitualmente, mas ainda não foi implementada nem testada. A sonda de revisão é apenas um experimento anterior e não valida coordenadas de mouse, navegação direcional ou identificação de controles. Clique e arrastar continuam sendo aproveitados dos comandos existentes do NVDA como proposta, não como integração já implementada pelo Mouse Atlas.

## Referências técnicas

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: API](https://github.com/nvaccess/nvda/blob/master/source/api.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
