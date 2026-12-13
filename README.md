# Mouse Atlas

**Mouse Atlas** é um addon para NVDA que torna a exploração da tela pelo mouse mais acessível, inclusive em interfaces gráficas. O MVP está funcional e Anderson o considera pronto; os próximos ajustes e testes são melhorias pontuais, sem rebaixar o que já foi validado. O projeto está aberto ao público; contribuições e relatos são bem-vindos.

## Créditos

Mouse Atlas foi criado pela equipe ECJ (Eu Concego Jogar).

## Distribuição oficial gratuita

A distribuição oficial do Mouse Atlas é e será gratuita para quem usa o complemento. Os links oficiais do projeto são o [repositório no GitHub](https://github.com/concego/mouse-atlas) e a página de [releases oficiais](https://github.com/concego/mouse-atlas/releases). Não é necessário pagar ao autor para obter arquivos publicados nesses canais. Se alguém oferecer uma cópia como se fosse uma venda oficial do Mouse Atlas, essa cobrança não é feita nem autorizada pelo projeto; confira sempre os links acima.

A ECJ disponibiliza gratuitamente as cópias oficiais do Mouse Atlas nos links acima. O complemento usa a GNU GPL versão 2 para compatibilidade com o ecossistema de complementos do NVDA. A GPL permite redistribuição comercial por terceiros, desde que cumpram seus termos; este aviso comunica a distribuição gratuita oficial e não altera a licença.

## MVP funcional e uso diário

Anderson considera o MVP do Mouse Atlas pronto e funcional. As validações e os limites por cenário estão registrados abaixo; testes adicionais são melhorias pontuais.

Com NumLock ligado e os comandos `NVDA+Numpad`, a navegação, os cliques e a consulta da janela de referência foram testados manualmente por Anderson no NVDA real. As coordenadas sonoras do NVDA orientam a posição do ponteiro; a busca por elementos próximos depende dos objetos que o aplicativo expõe na árvore de acessibilidade.

O arraste foi concluído duas vezes no Explorador de Arquivos, movendo um arquivo para a pasta Destino e confirmando sua chegada. O addon pode informar que não conseguiu confirmar a seleção: essa fala não determina, por si só, se a operação foi concluída. Confira o resultado usando as informações acessíveis do aplicativo. Os detalhes técnicos desse teste estão em [Observações técnicas de desenvolvimento e validação](#observacoes-tecnicas-de-desenvolvimento-e-validacao).

O pacote instalável inicial é preparado para **NVDA 2026.3.2 ou mais recente**, que é a versão usada nos testes. Não houve testes em versões anteriores, então o projeto não declara compatibilidade com elas. A ajuda incluída no complemento está disponível em inglês e português do Brasil.

## Comandos de navegação e orientação

**Use o addon com o NumLock ligado.** Todos os comandos usam o mesmo padrão `NVDA+Numpad`; não é preciso alternar NumLock nem acrescentar Alt. As teclas `/`, `*`, `-` e `+` usam a identificação do NVDA para o numpad com NumLock ativo.

**Atenção à tecla NVDA:** com NumLock ligado, Numpad 0 vira o dígito 0 e deixa de funcionar como Numpad Insert. Se você usava Numpad Insert como tecla NVDA, use a tecla Insert separada (extended Insert) ou Caps Lock como modificador NVDA; caso contrário, os atalhos `NVDA+Numpad` não serão reconhecidos.

Os movimentos começam com passo preciso de 10 pixels por eixo. Repetir a mesma direção rapidamente acelera o passo para 20, 40 e no máximo 80 pixels por eixo; fazer uma pausa ou mudar de direção volta para 10 pixels. Nos movimentos diagonais, o passo atual é aplicado em cada eixo.

- `NVDA+Numpad 4`: mover para a esquerda;
- `NVDA+Numpad 6`: mover para a direita;
- `NVDA+Numpad 8`: mover para cima;
- `NVDA+Numpad 2`: mover para baixo;
- `NVDA+Numpad 7`: mover para o noroeste (cima e esquerda);
- `NVDA+Numpad 9`: mover para o nordeste (cima e direita);
- `NVDA+Numpad 1`: mover para o sudoeste (baixo e esquerda);
- `NVDA+Numpad 3`: mover para o sudeste (baixo e direita);
- `NVDA+Numpad 5`: anunciar as coordenadas X e Y do ponteiro e o que está sob ele (nome e tipo do objeto, ou que não há objeto identificado);
- `NVDA+Numpad Plus`: definir a janela em primeiro plano como referência e anunciar sua área e dimensões;
- `NVDA+Numpad Decimal`: anunciar um mapa falado dos até 5 objetos interativos acessíveis mais próximos num raio de 600 pixels ao redor do foco do teclado, com nome, tipo, direção e distância aproximada de cada um em relação ao foco. A busca é feita em fatias curtas para não travar o NVDA; pressionar o comando de novo cancela, e mover o ponteiro também cancela a busca antiga. O próprio objeto focado e os contêineres que o contêm não entram como resultado: a busca mapeia o entorno do foco. Se o foco não tiver localização utilizável, a busca usa o ponteiro como âncora e avisa isso no anúncio inicial.
- `NVDA+Numpad .` (tecla de ponto do numpad, acima do Enter, em teclados ABNT2): continuar a sessão de exploração na janela inteira onde está o foco, sem limite de raio. As buscas formam uma sessão única ancorada no foco: a busca curta guarda os resultados e a fronteira onde o raio cortou a árvore, e a ampla continua dali, sem revarrer o que a curta já andou; se a janela já foi toda explorada para aquele foco, ela reanuncia o mapa guardado. A sessão termina quando o foco muda de objeto.

Ao mover o ponteiro pelos comandos direcionais, o addon avisa quando ele cruza para dentro ou para fora da janela de referência e quando se aproxima de cada borda da janela ou do monitor, dentro da faixa de 20 pixels. Cada aproximação é anunciada uma vez; o aviso pode repetir após afastar-se e aproximar-se novamente.

## Ações de mouse

O mapeamento abaixo está implementado na branch `main` e incluído nesta prévia. Os comandos usam NumLock ligado e o padrão `NVDA+Numpad`. A seção [MVP funcional e uso diário](#mvp-funcional-e-uso-diario) resume os testes manuais e as orientações práticas.

- `NVDA+Numpad /`: mantém o botão esquerdo pressionado enquanto a tecla `/` é mantida; soltar `/` libera o botão. O anúncio é “Clique esquerdo pressionado” ou “Clique esquerdo duplo” se o intervalo entre eventos reais do mouse estiver dentro do limite do Windows. Cada acionamento envia apenas seu próprio clique; dois acionamentos próximos podem formar um duplo clique.
- `NVDA+Numpad *`: clique do meio, com anúncio; duas ativações rápidas são anunciadas como clique do meio duplo.
- `NVDA+Numpad -`: clique direito, com anúncio; duas ativações rápidas são anunciadas como clique direito duplo.
- `NVDA+Numpad 0`: primeiro pressionamento inicia o modo de arrastar e soltar com o botão esquerdo; mova o ponteiro; segundo pressionamento solta. Numpad 0 é reconhecido pelo addon nesse padrão de NumLock ligado.

Os cliques do meio/direito e o início/fim do arraste são enviados imediatamente quando o comando é acionado. No esquerdo, o botão é pressionado ao acionar `/` e liberado ao soltar a tecla. Os atalhos não incluem Alt, Ctrl ou Shift; não há espera pela soltura de um modificador.

O efeito depende do botão e do aplicativo: um clique esquerdo em um ícone da área de trabalho normalmente o seleciona, mas não inicia o programa; o clique esquerdo duplo abre o item. O clique direito abre o menu de contexto, onde se pode escolher **Propriedades**. O clique do meio depende do aplicativo (por exemplo, navegadores costumam usá-lo para abrir links em outra guia); não tem uma ação universal no desktop. Os anúncios de duplo clique correspondem ao intervalo entre os eventos de mouse enviados.

Ao iniciar o arraste, o addon anuncia a entrada no modo e consulta o objeto acessível sob o ponteiro. Se o NVDA reportar o estado `selected`, anuncia que o elemento está selecionado para arrastar; se não puder confirmar esse estado, diz isso explicitamente, sem afirmar que houve seleção. O segundo pressionamento anuncia o encerramento do modo. Se o addon for descarregado durante um arraste ou enquanto o botão esquerdo estiver mantido, ele tenta liberar o botão. A fala sobre seleção é apenas o retorno do addon; confira o resultado da operação nas informações acessíveis do aplicativo.

## Observações técnicas de desenvolvimento e validação

- Anderson validou manualmente no NVDA real, com NumLock ligado e comandos `NVDA+Numpad`, a navegação, os cliques e a consulta da janela de referência. Testou o arraste duas vezes no Explorador de Arquivos; o arquivo chegou à pasta Destino em ambos os testes. Estes são resultados relatados de uso real, não testes simulados.
- Durante o arraste houve algum atraso. Soltar a tecla NVDA, esperar um pouco e continuar reduziu o atraso, mas ele ainda ocorreu; o arraste foi concluído. Anderson considera que esse detalhe técnico talvez tenha pouca relevância para o uso diário. O comportamento não foi corrigido nem se afirma que o atraso desaparece.
- Nos testes de arraste, o addon anunciou que não conseguiu confirmar a seleção, embora a movimentação do arquivo tenha sido concluída. Essa confirmação continua sendo uma limitação do retorno do addon; não se afirma que foi corrigida.
- Arraste em jogos de navegador não foi testado; não há validação desse cenário.
- A submissão à Loja de Complementos deve aguardar a atualização da lista oficial de versões de API: em 6 de dezembro de 2026, a lista consultada ainda terminava em NVDA 2026.2, marcado como experimental, e não incluía 2026.3.2. O instalador do GitHub declara 2026.3.2 porque essa é a versão usada nos testes; confirmar a validação da Loja antes de submeter.

## Instalação para testar

A release [v0.2.15-alpha](https://github.com/concego/mouse-atlas/releases/tag/v0.2.15-alpha) disponibiliza o pacote instalável `mouseAtlas-0.2.15.nvda-addon`, além do código-fonte. Esta versão traz o mapa falado das buscas (até 5 controles ao redor do foco, com distância e direção) e a sessão de exploração incremental, em que a busca ampla continua de onde a curta parou, mantendo as buscas em volta do foco do teclado e a aceleração de movimento da 0.2.5. Baixe o arquivo `.nvda-addon` na seção Assets da release e abra-o para iniciar a instalação no NVDA. O pacote declara NVDA 2026.3.2 como versão mínima e última versão testada; não declara compatibilidade com versões anteriores.

A ajuda integrada ao complemento inclui versões em inglês e português do Brasil. Para testar o código diretamente pelo Developer Scratchpad:

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e copie para ela `mouseAtlas.py` da branch `main`.
3. Use **Recarregar plugins** no menu do NVDA.
4. Deixe o NumLock ligado e use como tecla NVDA o Insert separado (extended Insert) ou Caps Lock — não o Numpad Insert. Todos os comandos seguem `NVDA+Numpad`; a consulta do elemento próximo usa Numpad Decimal porque Numpad Enter já tem uma função no NVDA. Fora do pacote instalado, os anúncios ficam no idioma-base inglês.

## Escopo e limitações

A janela de referência usa a área que o NVDA reporta no momento em que ela é definida. Se mover, redimensionar ou maximizar a janela depois, defina o escopo de novo. A busca de proximidade não mapeia a janela inteira: parte do objeto sob o ponteiro e da janela em primeiro plano, examina apenas a vizinhança de 600 pixels ao redor do foco, poda galhos invisíveis/fora da tela ou fora desse raio e avança em fatias curtas. A busca ampla da tecla de ponto cobre a janela inteira onde está o foco no momento do acionamento, com limites maiores de tempo e de objetos. As duas buscas consideram papéis interativos conhecidos — incluindo campos editáveis e caixas de combinação — ou estado `clickable`, com limites de tempo e de objetos; se atingir um limite, anuncia que o resultado pode estar incompleto.

A detecção de proximidade depende dos objetos acessíveis e das áreas fornecidas pelo aplicativo. Elementos desenhados dentro de uma área gráfica sem representação acessível não podem ser descobertos por essa busca. O passo de movimento começa em 10 pixels por eixo e pode acelerar até 80 pixels ao repetir a mesma direção rapidamente; os avisos de borda usam uma faixa de 20 pixels.

## Configurações recomendadas do NVDA

Abra **NVDA → Preferências → Configurações → Mouse**. Os nomes podem variar conforme a versão ou o idioma.

1. **Habilitar rastreamento do mouse — ativado.** Mantém o anúncio nativo quando o mouse é movido fisicamente. O addon também chama o processamento de movimento do NVDA a cada passo do teclado.
2. **Anunciar o papel do objeto quando o mouse entra nele — ativado.** Pode acrescentar o tipo do controle, como botão ou lista, se o aplicativo fornecer essa informação.
3. **Unidade de texto do rastreamento do mouse — comece por linha.** Se a fala ficar fragmentada, teste parágrafo; palavra e caractere servem para inspeção mais granular.
4. **Reproduzir coordenadas sonoras quando o mouse se move — ativado.** Orienta a posição horizontal pelo balanço entre canais e a vertical pela altura do tom; não aponta, por si só, a direção de um controle.
5. **Controlar o volume das coordenadas pela luminosidade — desativado inicialmente.** É opcional e altera a intensidade segundo o brilho da tela, não a presença de alvos.

Em **Apresentação de objetos**, **Anunciar descrições de objetos** e **Anunciar dicas de ferramentas** podem acrescentar descrições/tooltips que o aplicativo forneça, mas também aumentar a fala.

## Releases

- [v0.2.15-alpha — mapa falado e sessão incremental](https://github.com/concego/mouse-atlas/releases/tag/v0.2.15-alpha): buscas anunciam até 5 controles ao redor do foco e a ampla continua a sessão da curta sem revarrer; a tabela de salto foi removida após tombar o NVDA na validação real.
- [v0.2.10-alpha — buscas em volta do foco e busca ampla](https://github.com/concego/mouse-atlas/releases/tag/v0.2.10-alpha): buscas ancoradas no foco do teclado, busca ampla na tecla de ponto ABNT2, Numpad 5 anunciando o objeto sob o ponteiro e distâncias honestas para ícones, validada no NVDA real.
- [v0.2.7-alpha — busca de proximidade corrigida](https://github.com/concego/mouse-atlas/releases/tag/v0.2.7-alpha): raio de 800 pixels, descida estruturada e busca em fatias canceláveis, validada no NVDA real.
- [v0.2.5-alpha — aceleração de movimento](https://github.com/concego/mouse-atlas/releases/tag/v0.2.5-alpha): repetição rápida na mesma direção acelera o passo de 10 para 20, 40 e no máximo 80 pixels; pausa ou mudança de direção restaura a precisão.
- [v0.2.4-alpha — correção do anúncio do clique esquerdo](https://github.com/concego/mouse-atlas/releases/tag/v0.2.4-alpha): anúncio simples “Clique esquerdo” e anúncio de clique duplo preservado.
- [v0.2.3-alpha — pacote instalável e ajuda bilíngue](https://github.com/concego/mouse-atlas/releases/tag/v0.2.3-alpha): pacote `.nvda-addon`, manifesto com NVDA 2026.3.2 mínimo/testado, interface localizada em pt_BR e ajuda em inglês/português do Brasil.
- [v0.2.2-alpha — MVP funcional](https://github.com/concego/mouse-atlas/releases/tag/v0.2.2-alpha): navegação, cliques e consulta da janela de referência validados no NVDA real; arraste concluído duas vezes no Explorador de Arquivos. As observações técnicas e os cenários ainda não testados estão discriminados nas notas da prévia.
- [v0.2.1-alpha — prévia pública](https://github.com/concego/mouse-atlas/releases/tag/v0.2.1-alpha): estado de navegação e orientação validado pelo usuário.
- [v0.2.0-alpha — prévia anterior](https://github.com/concego/mouse-atlas/releases/tag/v0.2.0-alpha).
- [v0.1.0-alpha — primeira prévia](https://github.com/concego/mouse-atlas/releases/tag/v0.1.0-alpha).

## Referências

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Guia do usuário do NVDA: configurações de Mouse](https://download.nvaccess.org/documentation/userGuide.html#MouseSettings)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
