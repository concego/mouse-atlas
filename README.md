# Mouse Atlas

**Mouse Atlas** é um addon experimental para NVDA que torna a exploração da tela pelo mouse mais acessível, inclusive em interfaces gráficas. O projeto está aberto ao público; contribuições e relatos são bem-vindos.

## Estado validado

O usuário testou e validou os recursos publicados na [v0.2.1-alpha](https://github.com/concego/mouse-atlas/releases/tag/v0.2.1-alpha), incluindo movimento, coordenadas, escopo da janela, elementos acessíveis próximos e avisos de borda. Em um teste posterior no desktop, confirmou que os comandos de navegação respondiam com NumLock ligado. A padronização abaixo para `NVDA+Numpad` e o envio imediato das ações ainda precisam de validação manual no NVDA.

As coordenadas sonoras do NVDA fornecem orientação geral da posição do ponteiro. A busca por elementos próximos continua limitada aos objetos que os aplicativos expõem na árvore de acessibilidade.

## Comandos de navegação e orientação

**Use o addon com o NumLock ligado.** Todos os comandos usam o mesmo padrão `NVDA+Numpad`; não é preciso alternar NumLock nem acrescentar Alt. As teclas `/`, `*`, `-` e `+` usam a identificação do NVDA para o numpad com NumLock ativo.

**Atenção à tecla NVDA:** com NumLock ligado, Numpad 0 vira o dígito 0 e deixa de funcionar como Numpad Insert. Se você usava Numpad Insert como tecla NVDA, use a tecla Insert separada (extended Insert) ou Caps Lock como modificador NVDA; caso contrário, os atalhos `NVDA+Numpad` não serão reconhecidos.

Os movimentos usam passo atual de 10 pixels por eixo. Nos movimentos diagonais, o ponteiro avança 10 pixels em cada eixo.

- `NVDA+Numpad 4`: mover para a esquerda;
- `NVDA+Numpad 6`: mover para a direita;
- `NVDA+Numpad 8`: mover para cima;
- `NVDA+Numpad 2`: mover para baixo;
- `NVDA+Numpad 7`: mover para o noroeste (cima e esquerda);
- `NVDA+Numpad 9`: mover para o nordeste (cima e direita);
- `NVDA+Numpad 1`: mover para o sudoeste (baixo e esquerda);
- `NVDA+Numpad 3`: mover para o sudeste (baixo e direita);
- `NVDA+Numpad 5`: anunciar as coordenadas X e Y do ponteiro;
- `NVDA+Numpad Plus`: definir a janela em primeiro plano como referência e anunciar sua área e dimensões;
- `NVDA+Numpad Decimal`: anunciar o objeto interativo acessível mais próximo dentro da janela de referência, incluindo nome, tipo, direção e distância aproximada. Se o ponteiro estiver sobre um controle encontrado, anuncia esse controle.

Ao mover o ponteiro pelos comandos direcionais, o addon avisa quando ele cruza para dentro ou para fora da janela de referência e quando se aproxima de cada borda da janela ou do monitor, dentro da faixa de 20 pixels. Cada aproximação é anunciada uma vez; o aviso pode repetir após afastar-se e aproximar-se novamente.

## Ações de mouse em desenvolvimento na `main`

O mapeamento abaixo está implementado no código atual da branch `main`, mas **ainda não faz parte das releases publicadas nem foi testado pelo usuário nesta combinação de atalhos**. Use NumLock ligado e o padrão `NVDA+Numpad`:

- `NVDA+Numpad /`: mantém o botão esquerdo pressionado enquanto a tecla `/` é mantida; soltar `/` libera o botão. O anúncio é “Clique esquerdo pressionado” ou “Clique esquerdo duplo” se o intervalo entre eventos reais do mouse estiver dentro do limite do Windows. Cada acionamento envia apenas seu próprio clique; dois acionamentos próximos podem formar um duplo clique.
- `NVDA+Numpad *`: clique do meio, com anúncio; duas ativações rápidas são anunciadas como clique do meio duplo.
- `NVDA+Numpad -`: clique direito, com anúncio; duas ativações rápidas são anunciadas como clique direito duplo.
- `NVDA+Numpad 0`: primeiro pressionamento inicia o modo de arrastar e soltar com o botão esquerdo; mova o ponteiro; segundo pressionamento solta. Numpad 0 é reconhecido pelo addon nesse padrão de NumLock ligado.

Os cliques do meio/direito e o início/fim do arraste são enviados imediatamente quando o comando é acionado. No esquerdo, o botão é pressionado ao acionar `/` e liberado ao soltar a tecla. Os atalhos não incluem Alt, Ctrl ou Shift; não há espera pela soltura de um modificador.

O efeito depende do botão e do aplicativo: um clique esquerdo em um ícone da área de trabalho normalmente o seleciona, mas não inicia o programa; o clique esquerdo duplo abre o item. O clique direito abre o menu de contexto, onde se pode escolher **Propriedades**. O clique do meio depende do aplicativo (por exemplo, navegadores costumam usá-lo para abrir links em outra guia); não tem uma ação universal no desktop. Os anúncios de duplo clique correspondem ao intervalo entre os eventos de mouse enviados.

Ao iniciar o arraste, o addon anuncia a entrada no modo e consulta o objeto acessível sob o ponteiro. Se o NVDA reportar o estado `selected`, anuncia que o elemento está selecionado para arrastar; se não puder confirmar esse estado, diz isso explicitamente, sem afirmar que houve seleção. O segundo pressionamento anuncia o encerramento do modo. Se o addon for descarregado durante um arraste ou enquanto o botão esquerdo estiver mantido, ele tenta liberar o botão.

## Instalação para testar

A release [v0.2.1-alpha](https://github.com/concego/mouse-atlas/releases/tag/v0.2.1-alpha) inclui o código-fonte validado até a navegação e orientação, não as ações de mouse em desenvolvimento acima. Para testar o código mais recente da branch `main` pelo Developer Scratchpad:

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e copie para ela `mouseAtlas.py` da branch `main`.
3. Use **Recarregar plugins** no menu do NVDA.
4. Deixe o NumLock ligado e use como tecla NVDA o Insert separado (extended Insert) ou Caps Lock — não o Numpad Insert. Todos os comandos do Mouse Atlas seguem `NVDA+Numpad`; a consulta do elemento próximo usa Numpad Decimal porque Numpad Enter já tem uma função no NVDA. O mapeamento atualizado ainda não foi testado no NVDA. Teste primeiro um movimento; depois, em uma área segura, teste clique esquerdo simples e duplo, clique do meio/direito e, por último, arraste com um arquivo de teste.

O repositório ainda não fornece um pacote `.nvda-addon` instalável. As ações de clique/arraste em `main` são código de desenvolvimento, não uma release pública validada.

## Escopo e limitações

A janela de referência usa a área que o NVDA reporta no momento em que ela é definida. Se mover, redimensionar ou maximizar a janela depois, defina o escopo de novo. A busca percorre a árvore de objetos acessíveis da janela, considera papéis interativos conhecidos ou estado `clickable`, ignora objetos invisíveis/fora da tela e limita a busca a 2.000 objetos.

A detecção de proximidade depende dos objetos acessíveis e das áreas fornecidas pelo aplicativo. Elementos desenhados dentro de uma área gráfica sem representação acessível não podem ser descobertos por essa busca. O passo de movimento é fixo em 10 pixels por eixo e os avisos de borda usam uma faixa de 20 pixels.

## Configurações recomendadas do NVDA

Abra **NVDA → Preferências → Configurações → Mouse**. Os nomes podem variar conforme a versão ou o idioma.

1. **Habilitar rastreamento do mouse — ativado.** Mantém o anúncio nativo quando o mouse é movido fisicamente. O addon também chama o processamento de movimento do NVDA a cada passo do teclado.
2. **Anunciar o papel do objeto quando o mouse entra nele — ativado.** Pode acrescentar o tipo do controle, como botão ou lista, se o aplicativo fornecer essa informação.
3. **Unidade de texto do rastreamento do mouse — comece por linha.** Se a fala ficar fragmentada, teste parágrafo; palavra e caractere servem para inspeção mais granular.
4. **Reproduzir coordenadas sonoras quando o mouse se move — ativado.** Orienta a posição horizontal pelo balanço entre canais e a vertical pela altura do tom; não aponta, por si só, a direção de um controle.
5. **Controlar o volume das coordenadas pela luminosidade — desativado inicialmente.** É opcional e altera a intensidade segundo o brilho da tela, não a presença de alvos.

Em **Apresentação de objetos**, **Anunciar descrições de objetos** e **Anunciar dicas de ferramentas** podem acrescentar descrições/tooltips que o aplicativo forneça, mas também aumentar a fala.

## Releases

- [v0.2.1-alpha — prévia pública](https://github.com/concego/mouse-atlas/releases/tag/v0.2.1-alpha): estado de navegação e orientação validado pelo usuário.
- [v0.2.0-alpha — prévia anterior](https://github.com/concego/mouse-atlas/releases/tag/v0.2.0-alpha).
- [v0.1.0-alpha — primeira prévia](https://github.com/concego/mouse-atlas/releases/tag/v0.1.0-alpha).

## Referências

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Guia do usuário do NVDA: configurações de Mouse](https://download.nvaccess.org/documentation/userGuide.html#MouseSettings)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
