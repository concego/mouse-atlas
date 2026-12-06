# Mouse Atlas

**Mouse Atlas** é um addon experimental para NVDA que busca tornar a exploração da tela pelo mouse mais acessível, inclusive em interfaces gráficas.

## Estado atual

O protótipo move o ponteiro com o teclado em oito direções e anuncia as coordenadas quando solicitado. O NVDA anuncia conteúdo acessível sob o ponteiro e mantém seus comandos nativos para cliques e arraste.

O usuário testou os movimentos cardinais e diagonais, confirmou o anúncio de coordenadas e relatou que o NVDA lê boa parte dos ícones da área de trabalho e também a barra de ferramentas. As coordenadas sonoras do NVDA fornecem orientação geral da posição do ponteiro.

A versão de desenvolvimento agora acrescenta dois experimentos ainda não testados no NVDA real: **escopo e alertas de borda da janela** e **busca sob demanda do objeto interativo acessível mais próximo**. A release [v0.1.0-alpha](https://github.com/concego/mouse-atlas/releases/tag/v0.1.0-alpha) antecede essas mudanças; o código mais recente está na branch `main` e não foi publicado numa nova release.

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
- `NVDA+Alt+Numpad Enter`: anunciar o objeto interativo acessível mais próximo dentro da janela de referência, com direção e distância aproximada. Se o ponteiro já estiver sobre um controle encontrado, anuncia esse controle.

Ao mover o ponteiro com os comandos direcionais, o protótipo também anuncia quando ele cruza para dentro ou para fora da janela de referência e quando entra na faixa de 20 pixels de uma borda da janela ou do monitor. Cada aproximação é anunciada uma vez; ao afastar-se e aproximar-se de novo, o alerta pode repetir.

O Mouse Atlas não implementa cliques. Use os comandos nativos do NVDA para clique esquerdo/direito e para travar/liberar botões ao arrastar.

## Código e teste

O código está em `globalPlugins/mouseAtlas.py`. Para testar pelo Developer Scratchpad:

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e coloque nela a versão mais recente de `mouseAtlas.py` da branch `main`.
3. Use **Recarregar plugins** no menu do NVDA.
4. Com a janela do Audacity em primeiro plano, pressione `NVDA+Alt+Numpad Plus`. Anote o título, X/Y, largura e altura anunciados; confira se correspondem à janela que você quer delimitar.
5. Mova o ponteiro em direção a cada borda da janela e observe o aviso ao aproximar-se. Continue para fora e de volta para conferir os avisos de saída e reentrada.
6. Dentro da janela, pressione `NVDA+Alt+Numpad Enter` em posições diferentes. Confira se o nome, tipo, direção e distância do controle mais próximo fazem sentido.
7. Experimente também sobre ícones da área de trabalho e sobre a barra de ferramentas.

O escopo é uma fotografia da área que o NVDA reporta para a janela em primeiro plano no momento em que você define a referência. Se mover, redimensionar ou maximizar a janela depois, defina o escopo de novo. A busca percorre a árvore de objetos acessíveis da janela, considera objetos com papéis interativos conhecidos ou estado `clickable`, ignora objetos invisíveis/fora da tela e limita a busca a 2.000 objetos. Sobreposições, árvores incompletas ou controles que o aplicativo não expõe podem levar a resultados ausentes ou imprecisos.

A sintaxe Python foi verificada e a lógica de escopo, proximidade e transições de borda foi exercitada com objetos simulados. **As novas funções ainda não foram carregadas nem validadas no NVDA/Audacity.** Os testes simulados não confirmam que o NVDA exponha a janela e os controles do Audacity com posições corretas, nem que a busca seja rápida o bastante em árvores reais.

## Configurações recomendadas do NVDA

Abra **NVDA → Preferências → Configurações → Mouse**. Os nomes podem variar conforme a versão ou o idioma.

1. **Habilitar rastreamento do mouse — ativado.** Mantém o anúncio nativo quando o mouse é movido fisicamente. O protótipo também chama diretamente o processamento de movimento do NVDA a cada passo do teclado.
2. **Anunciar o papel do objeto quando o mouse entra nele — ativado.** Pode acrescentar o tipo do controle, como botão ou lista, se o aplicativo fornecer essa informação.
3. **Unidade de texto do rastreamento do mouse — comece por linha.** Se a fala ficar fragmentada, teste parágrafo; palavra e caractere servem para uma inspeção textual mais granular.
4. **Reproduzir coordenadas sonoras quando o mouse se move — ativado.** Orienta a posição horizontal pelo balanço entre canais e a vertical pela altura do tom; não aponta, por si só, a direção de um controle.
5. **Controlar o volume das coordenadas pela luminosidade — desativado no primeiro teste.** É opcional e altera a intensidade segundo o brilho da tela, não a presença de alvos.

Em **Apresentação de objetos**, **Anunciar descrições de objetos** e **Anunciar dicas de ferramentas** podem acrescentar descrições/tooltips que o aplicativo forneça, mas também aumentar a fala.

As configurações melhoram a apresentação do que já está acessível; não descobrem elementos gráficos que o aplicativo não expõe como objetos acessíveis.

## Limitações e próximos passos

- A orientação de proximidade depende da árvore de acessibilidade e dos retângulos que o NVDA recebe; ainda precisa ser validada no Audacity e no desktop.
- Um controle desenhado numa área gráfica sem objeto acessível não será descoberto por essa busca.
- Confirmar se a área e as dimensões reportadas para a janela correspondem à borda física percebida pelo usuário.
- Avaliar se avisos a 20 pixels das bordas são úteis e se interrompem fala demais.
- Medir o tempo de busca em janelas maiores e verificar possíveis conflitos de atalhos.

## Referências

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Guia do usuário do NVDA: configurações de Mouse](https://download.nvaccess.org/documentation/userGuide.html#MouseSettings)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
