# Mouse Atlas

**Mouse Atlas** é um addon experimental para NVDA que busca tornar a exploração da tela pelo mouse mais acessível, inclusive em interfaces gráficas. O projeto está aberto para testes públicos e feedback; esta ainda é uma prévia, não uma versão final.

## Estado atual

O protótipo move o ponteiro com o teclado em oito direções e anuncia as coordenadas quando solicitado. O NVDA anuncia conteúdo acessível sob o ponteiro e mantém seus comandos nativos para cliques e arraste.

O usuário testou os movimentos cardinais e diagonais, confirmou o anúncio de coordenadas e relatou que o NVDA lê boa parte dos ícones da área de trabalho e também a barra de ferramentas. As coordenadas sonoras do NVDA fornecem orientação geral da posição do ponteiro.

A versão atual também inclui dois recursos experimentais para avaliação pública:

- definir uma janela de referência, consultar a área e suas dimensões e receber avisos de proximidade da borda e de entrada/saída;
- procurar, sob demanda, o objeto interativo acessível mais próximo e anunciar seu nome, tipo, direção e distância aproximada.

Esses dois recursos foram verificados por revisão de código e testes simulados, mas ainda precisam de validação em execução no NVDA e nos aplicativos de destino. Os relatos de teste público ajudarão a determinar se as áreas de janela e os controles são identificados corretamente.

## Comandos experimentais

Os movimentos usam passo provisório de 10 pixels por eixo. Nos movimentos diagonais, o ponteiro avança 10 pixels em cada eixo.

- `NVDA+Alt+Numpad 4`: mover para a esquerda;
- `NVDA+Alt+Numpad 6`: mover para a direita;
- `NVDA+Alt+Numpad 8`: mover para cima;
- `NVDA+Alt+Numpad 2`: mover para baixo;
- `NVDA+Alt+Numpad 7`: mover para o noroeste (cima e esquerda);
- `NVDA+Alt+Numpad 9`: mover para o nordeste (cima e direita);
- `NVDA+Alt+Numpad 1`: mover para o sudoeste (baixo e esquerda);
- `NVDA+Alt+Numpad 3`: mover para o sudeste (baixo e direita);
- `NVDA+Alt+Numpad 5`: anunciar as coordenadas X e Y do ponteiro;
- `NVDA+Alt+Numpad Plus`: definir a janela em primeiro plano como janela de referência e anunciar sua área e dimensões;
- `NVDA+Alt+Numpad Enter`: anunciar o objeto interativo acessível mais próximo dentro da janela de referência, com direção e distância aproximada. Se o ponteiro estiver sobre um controle encontrado, anuncia esse controle.

Ao mover o ponteiro com os comandos direcionais, o protótipo também anuncia quando cruza para dentro ou para fora da janela de referência e quando entra na faixa de 20 pixels de uma borda da janela ou do monitor. Cada aproximação é anunciada uma vez; ao afastar-se e aproximar-se de novo, o alerta pode repetir.

O Mouse Atlas não implementa cliques. Use os comandos nativos do NVDA para clique esquerdo/direito e para travar/liberar botões ao arrastar.

## Teste pelo Developer Scratchpad

O código está em `globalPlugins/mouseAtlas.py`.

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e coloque nela a versão mais recente de `mouseAtlas.py`.
3. Use **Recarregar plugins** no menu do NVDA.
4. Com o Audacity em primeiro plano, pressione `NVDA+Alt+Numpad Plus`. Anote o título, X/Y, largura e altura anunciados; confira se correspondem à janela que você quer delimitar.
5. Mova o ponteiro em direção a cada borda da janela e observe o aviso ao aproximar-se. Continue para fora e de volta para conferir os avisos de saída e reentrada.
6. Dentro da janela, pressione `NVDA+Alt+Numpad Enter` em posições diferentes. Confira se o nome, tipo, direção e distância do controle mais próximo fazem sentido.
7. Experimente também sobre ícones da área de trabalho e sobre a barra de ferramentas.

O escopo é uma fotografia da área que o NVDA reporta para a janela em primeiro plano quando você define a referência. Se mover, redimensionar ou maximizar a janela depois, defina o escopo de novo. A busca percorre a árvore de objetos acessíveis da janela, considera objetos com papéis interativos conhecidos ou estado `clickable`, ignora objetos invisíveis/fora da tela e limita a busca a 2.000 objetos. Sobreposições, árvores incompletas ou controles que o aplicativo não expõe podem levar a resultados ausentes ou imprecisos.

## Configurações recomendadas do NVDA

Abra **NVDA → Preferências → Configurações → Mouse**. Os nomes podem variar conforme a versão ou o idioma.

1. **Habilitar rastreamento do mouse — ativado.** Mantém o anúncio nativo quando o mouse é movido fisicamente. O protótipo também chama diretamente o processamento de movimento do NVDA a cada passo do teclado.
2. **Anunciar o papel do objeto quando o mouse entra nele — ativado.** Pode acrescentar o tipo do controle, como botão ou lista, se o aplicativo fornecer essa informação.
3. **Unidade de texto do rastreamento do mouse — comece por linha.** Se a fala ficar fragmentada, teste parágrafo; palavra e caractere servem para uma inspeção textual mais granular.
4. **Reproduzir coordenadas sonoras quando o mouse se move — ativado.** Orienta a posição horizontal pelo balanço entre canais e a vertical pela altura do tom; não aponta, por si só, a direção de um controle.
5. **Controlar o volume das coordenadas pela luminosidade — desativado no primeiro teste.** É opcional e altera a intensidade segundo o brilho da tela, não a presença de alvos.

Em **Apresentação de objetos**, **Anunciar descrições de objetos** e **Anunciar dicas de ferramentas** podem acrescentar descrições/tooltips que o aplicativo forneça, mas também aumentar a fala.

As configurações melhoram a apresentação do que já está acessível; não descobrem elementos gráficos que o aplicativo não expõe como objetos acessíveis.

## Limitações e feedback

- A orientação de proximidade depende da árvore de acessibilidade e dos retângulos que o NVDA recebe. Um controle desenhado numa área gráfica sem objeto acessível não será descoberto por essa busca.
- A identificação das dimensões da janela, avisos a 20 pixels das bordas e os resultados de proximidade ainda estão sujeitos a validação em execução.
- O passo de movimento é fixo em 10 pixels por eixo e pode não ser ideal para todos os cenários.
- O código-fonte é para teste pelo Developer Scratchpad; **esta release não inclui um pacote `.nvda-addon` instalável**.

Ao relatar um resultado, inclua a versão do NVDA, o aplicativo, a combinação usada e o que foi anunciado ou deixou de ser anunciado. Diga também se a janela estava maximizada ou redimensionada.

## Releases

- [v0.2.0-alpha — prévia pública para testes](https://github.com/concego/mouse-atlas/releases/tag/v0.2.0-alpha): inclui os recursos experimentais de janela de referência, bordas e busca de proximidade.
- [v0.1.0-alpha — prévia anterior](https://github.com/concego/mouse-atlas/releases/tag/v0.1.0-alpha).

## Referências

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Guia do usuário do NVDA: configurações de Mouse](https://download.nvaccess.org/documentation/userGuide.html#MouseSettings)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
