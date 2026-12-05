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
5. Configure o feedback do NVDA pelas recomendações abaixo.

A release atual é uma prévia de código-fonte. **Ainda não há pacote `.nvda-addon` instalável.**

## Configurações recomendadas do NVDA

Abra **NVDA → Preferências → Configurações → Mouse**. Os nomes podem variar um pouco conforme a versão ou o idioma do NVDA.

1. **Habilitar rastreamento do mouse — ativado.** Mantém ativo o anúncio nativo quando o mouse é movido fisicamente. O protótipo também chama diretamente o processamento de movimento do NVDA a cada passo do teclado; essa opção não faz aparecer informação que o aplicativo não fornece.
2. **Anunciar o papel do objeto quando o mouse entra nele — ativado.** Acrescenta o tipo do objeto, como botão ou lista, quando o NVDA recebe essa informação. É a opção mais importante para complementar a fala do texto com identificação do controle.
3. **Unidade de texto do rastreamento do mouse — comece por linha.** Tende a dar contexto sem ler tanto quanto parágrafo; se a fala ficar fragmentada, teste parágrafo. Palavra ou caractere podem ser úteis para inspeção mais detalhada de texto, mas são mais granulares.
4. **Reproduzir coordenadas sonoras quando o mouse se move — ativado.** Dá orientação espacial geral: posição horizontal pelo balanço entre canais e vertical pela altura do tom. O usuário já confirmou que esse feedback funciona com o protótipo. Não aponta, por si só, a direção de um controle.
5. **Controlar o volume das coordenadas pela luminosidade — deixe desativado no primeiro teste.** É opcional e muda a intensidade do sinal conforme o brilho da tela; não é uma indicação de presença de controle.

Em **NVDA → Preferências → Configurações → Apresentação de objetos**, pode ser útil ativar **Anunciar descrições de objetos** e **Anunciar dicas de ferramentas**. Isso pode acrescentar descrições ou tooltips quando o aplicativo as fornece, mas também pode aumentar a quantidade de fala.

Essas configurações ajustam o feedback sobre o que já está acessível ao NVDA. Elas não descobrem controles gráficos que o aplicativo não expõe como objetos acessíveis.

## Próxima etapa

Investigar se é possível detectar objetos interativos e suas áreas de tela na janela em uso, para fornecer orientação direcional sobre alvos próximos sem depender de busca aleatória. Isso pode não ser possível para elementos que o aplicativo não expõe como objetos acessíveis.

## Referências

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Guia do usuário do NVDA: configurações de Mouse](https://download.nvaccess.org/documentation/userGuide.html#MouseSettings)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
