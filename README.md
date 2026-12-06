# Mouse Atlas

**Mouse Atlas** é um addon experimental para NVDA que torna a exploração da tela pelo mouse mais acessível, inclusive em interfaces gráficas. O projeto está aberto ao público; contribuições e relatos são bem-vindos.

## Estado validado

O addon move o ponteiro com o teclado em oito direções e anuncia as coordenadas quando solicitado. O NVDA anuncia conteúdo acessível sob o ponteiro e mantém seus comandos nativos para cliques e arraste.

O usuário testou e validou o comportamento implementado neste estado: movimento cardinal e diagonal, anúncio de coordenadas, leitura de boa parte dos ícones da área de trabalho e da barra de ferramentas, consulta do tamanho da janela, anúncio do elemento interativo acessível mais próximo e avisos de proximidade das quatro bordas da janela. Também há avisos quando o ponteiro entra ou sai da janela de referência.

As coordenadas sonoras do NVDA fornecem orientação geral da posição do ponteiro. Os recursos descritos acima foram validados pelo usuário no estado atual do addon; a busca continua limitada aos elementos que os aplicativos expõem na árvore de acessibilidade.

## Comandos

Os movimentos usam passo atual de 10 pixels por eixo. Nos movimentos diagonais, o ponteiro avança 10 pixels em cada eixo.

- `NVDA+Alt+Numpad 4`: mover para a esquerda;
- `NVDA+Alt+Numpad 6`: mover para a direita;
- `NVDA+Alt+Numpad 8`: mover para cima;
- `NVDA+Alt+Numpad 2`: mover para baixo;
- `NVDA+Alt+Numpad 7`: mover para o noroeste (cima e esquerda);
- `NVDA+Alt+Numpad 9`: mover para o nordeste (cima e direita);
- `NVDA+Alt+Numpad 1`: mover para o sudoeste (baixo e esquerda);
- `NVDA+Alt+Numpad 3`: mover para o sudeste (baixo e direita);
- `NVDA+Alt+Numpad 5`: anunciar as coordenadas X e Y do ponteiro;
- `NVDA+Alt+Numpad Plus`: definir a janela em primeiro plano como referência e anunciar sua área e dimensões;
- `NVDA+Alt+Numpad Enter`: anunciar o objeto interativo acessível mais próximo dentro da janela de referência, incluindo nome, tipo, direção e distância aproximada. Se o ponteiro estiver sobre um controle encontrado, anuncia esse controle.

Ao mover o ponteiro pelos comandos direcionais, o addon avisa quando ele cruza para dentro ou para fora da janela de referência e quando se aproxima de cada borda da janela ou do monitor, dentro da faixa de 20 pixels. Cada aproximação é anunciada uma vez; o aviso pode repetir após afastar-se e aproximar-se novamente.

O Mouse Atlas não implementa cliques. Use os comandos nativos do NVDA para clicar com os botões esquerdo/direito e travar/liberar botões ao arrastar.

## Instalação para testar

O código está em `globalPlugins/mouseAtlas.py` e pode ser carregado pelo Developer Scratchpad:

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e copie para ela `mouseAtlas.py` desta release.
3. Use **Recarregar plugins** no menu do NVDA.
4. Use os comandos acima para mover o ponteiro, definir a janela de referência, consultar o elemento próximo e testar as bordas.

Esta release contém o código-fonte para o Developer Scratchpad; **não inclui um pacote `.nvda-addon` instalável**.

## Escopo e limitações

A janela de referência usa a área que o NVDA reporta no momento em que ela é definida. Se mover, redimensionar ou maximizar a janela depois, defina o escopo de novo. A busca percorre a árvore de objetos acessíveis da janela, considera papéis interativos conhecidos ou estado `clickable`, ignora objetos invisíveis/fora da tela e limita a busca a 2.000 objetos.

A detecção de proximidade depende dos objetos acessíveis e das áreas fornecidas pelo aplicativo. Elementos desenhados dentro de uma área gráfica sem representação acessível não podem ser descobertos por essa busca. O passo de movimento é fixo em 10 pixels por eixo e os avisos de borda usam uma faixa de 20 pixels; ambos podem ser revisados com base em testes futuros.

## Configurações recomendadas do NVDA

Abra **NVDA → Preferências → Configurações → Mouse**. Os nomes podem variar conforme a versão ou o idioma.

1. **Habilitar rastreamento do mouse — ativado.** Mantém o anúncio nativo quando o mouse é movido fisicamente. O addon também chama o processamento de movimento do NVDA a cada passo do teclado.
2. **Anunciar o papel do objeto quando o mouse entra nele — ativado.** Pode acrescentar o tipo do controle, como botão ou lista, se o aplicativo fornecer essa informação.
3. **Unidade de texto do rastreamento do mouse — comece por linha.** Se a fala ficar fragmentada, teste parágrafo; palavra e caractere servem para inspeção mais granular.
4. **Reproduzir coordenadas sonoras quando o mouse se move — ativado.** Orienta a posição horizontal pelo balanço entre canais e a vertical pela altura do tom; não aponta, por si só, a direção de um controle.
5. **Controlar o volume das coordenadas pela luminosidade — desativado inicialmente.** É opcional e altera a intensidade segundo o brilho da tela, não a presença de alvos.

Em **Apresentação de objetos**, **Anunciar descrições de objetos** e **Anunciar dicas de ferramentas** podem acrescentar descrições/tooltips que o aplicativo forneça, mas também aumentar a fala.

As configurações melhoram a apresentação do que já está acessível; não descobrem elementos gráficos que o aplicativo não expõe como objetos acessíveis.

## Releases

- [v0.2.1-alpha — prévia pública](https://github.com/concego/mouse-atlas/releases/tag/v0.2.1-alpha): estado validado, com orientações por janela, bordas e proximidade.
- [v0.2.0-alpha — prévia anterior](https://github.com/concego/mouse-atlas/releases/tag/v0.2.0-alpha).
- [v0.1.0-alpha — primeira prévia](https://github.com/concego/mouse-atlas/releases/tag/v0.1.0-alpha).

## Referências

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Guia do usuário do NVDA: configurações de Mouse](https://download.nvaccess.org/documentation/userGuide.html#MouseSettings)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
