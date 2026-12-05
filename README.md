# Mouse Atlas

**Mouse Atlas** é um addon experimental para NVDA que busca tornar a exploração da tela pelo mouse mais acessível, inclusive em interfaces gráficas.

## Estado atual

O protótipo permite mover o ponteiro com o teclado em oito direções e consultar sua posição em coordenadas quando solicitado. O NVDA continua responsável por anunciar o conteúdo acessível encontrado sob o ponteiro, e seus comandos nativos continuam cuidando dos cliques e do arraste.

O usuário testou os movimentos cardinais e diagonais, confirmou que o anúncio sob demanda de coordenadas funciona e relatou que o NVDA lê boa parte dos ícones da área de trabalho e também a barra de ferramentas. As coordenadas sonoras do NVDA fornecem orientação geral da posição do ponteiro na tela.

**Limitação atual:** ainda falta uma forma de orientar a pessoa para encontrar alvos próximos — em que direção estão, qual a relação espacial deles com o ponteiro e como evitar passar por eles sem perceber. A descoberta de alvos a partir de suas áreas acessíveis na tela é o próximo problema a investigar. O que pode ser encontrado depende das informações expostas pelo aplicativo.

## Comandos experimentais

Os movimentos usam um passo provisório de 10 pixels por eixo. Nos movimentos diagonais, o ponteiro avança 10 pixels em cada eixo.

- `NVDA+Alt+Numpad 4`: mover para a esquerda;
- `NVDA+Alt+Numpad 6`: mover para a direita;
- `NVDA+Alt+Numpad 8`: mover para cima;
- `NVDA+Alt+Numpad 2`: mover para baixo;
- `NVDA+Alt+Numpad 7`: mover para o noroeste (cima e esquerda);
- `NVDA+Alt+Numpad 9`: mover para o nordeste (cima e direita);
- `NVDA+Alt+Numpad 1`: mover para o sudoeste (baixo e esquerda);
- `NVDA+Alt+Numpad 3`: mover para o sudeste (baixo e direita);
- `NVDA+Alt+Numpad 5`: anunciar as coordenadas X e Y do ponteiro.

O protótipo não implementa cliques. Use os comandos nativos do NVDA para clique esquerdo/direito e para travar/liberar botões ao arrastar.

## Código e teste

O código está em `globalPlugins/mouseAtlas.py`. Para testar pelo Developer Scratchpad:

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e coloque nela `mouseAtlas.py` deste repositório.
3. Use **Recarregar plugins** no menu do NVDA.
4. Use os comandos do numpad para mover o ponteiro e `NVDA+Alt+Numpad 5` para consultar sua posição.
5. Ative as coordenadas sonoras nas configurações de Mouse do NVDA se quiser receber orientação espacial em áudio.

A release atual é uma prévia de código-fonte. **Ainda não há pacote `.nvda-addon` instalável.**

## Configurações do NVDA que afetam o feedback

- **Habilitar rastreamento do mouse:** mantenha ligado para o NVDA anunciar conteúdo sob o ponteiro.
- **Anunciar o papel do objeto quando o mouse entra nele:** pode acrescentar tipo e estado do objeto, conforme os dados que o aplicativo expõe.
- **Unidade de texto do rastreamento:** caractere, palavra, linha ou parágrafo; afeta o detalhamento do texto quando disponível, mas não revela controles gráficos ausentes na árvore de acessibilidade.
- **Reproduzir coordenadas sonoras quando o mouse se move:** orienta a posição horizontal e vertical do ponteiro, mas não aponta a direção de um alvo.
- **Anunciar dicas de ferramentas** em Apresentação de objetos: pode ajudar nos controles que fornecem tooltips.

## Próxima etapa

Investigar se é possível detectar objetos interativos e suas áreas de tela na janela em uso, para fornecer orientação direcional sobre alvos próximos sem depender de busca aleatória. Isso pode não ser possível para elementos que o aplicativo não expõe como objetos acessíveis.

## Referências

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Guia do usuário do NVDA: configurações de Mouse](https://download.nvaccess.org/documentation/userGuide.html#MouseSettings)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
