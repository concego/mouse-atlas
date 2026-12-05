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

Os movimentos direcionais usam passos provisórios de 10 pixels por eixo; os diagonais deslocam 10 pixels em cada eixo. As coordenadas são anunciadas sob demanda, para dar uma referência de localização sem acrescentar números a cada movimento e competir com a fala de controles e conteúdo.

Cada movimento chama o processamento de mouse do NVDA para consultar o objeto sob o ponteiro e aproveitar o anúncio de conteúdo que o NVDA já faz quando ele muda. Os resultados dependem do que o aplicativo expõe: uma área gráfica inteira representada como um único objeto pode não revelar seus alvos internos.

O Mouse Atlas não implementa cliques. A ideia é aproveitar os comandos nativos do NVDA para clique esquerdo/direito e para travar/liberar botões ao arrastar.

## Primeiro caso de teste

O Audacity é o primeiro aplicativo de teste, especialmente suas áreas gráficas, como faixas e linha do tempo. O objetivo inicial é observar o que o NVDA anuncia quando o ponteiro é movido por elas e se o conteúdo anunciado muda de forma útil.

## Protótipo

O arquivo `globalPlugins/mouseAtlas.py` contém um protótipo experimental de movimento direcional do ponteiro e consulta ao objeto sob ele. Ele substituiu o experimento anterior baseado em posição de texto, que não corresponde ao objetivo atual.

### Teste pelo Developer Scratchpad

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e coloque nela `mouseAtlas.py` deste repositório.
3. Use **Recarregar plugins** no menu do NVDA.
4. No Audacity, pressione `NVDA+Alt+Numpad 4`, `6`, `8` ou `2` para deslocar o ponteiro nos eixos horizontal e vertical; use `7`, `9`, `1` ou `3` para movimentos diagonais.
5. Pressione `NVDA+Alt+Numpad 5` quando quiser ouvir as coordenadas X e Y atuais.
6. Observe e relate o que o NVDA anuncia ao atravessar controles, faixas e linha do tempo.

O usuário confirmou que uma versão anterior do protótipo move o ponteiro e que o NVDA lê comandos quando o ponteiro passa por cima deles. O anúncio de coordenadas sob demanda também foi testado e funciona. Os comandos diagonais foram adicionados depois e ainda precisam ser testados. O passo de 10 pixels, as combinações de teclas e o comportamento em telas com múltiplos monitores também precisam ser avaliados. O protótipo não clica nem arrasta por conta própria.

## Próximos pontos a investigar

- Se os movimentos diagonais funcionam como esperado e se o passo por eixo é adequado.
- Se precisamos de passos finos e grossos ajustáveis.
- O que o Audacity anuncia ao percorrer diferentes partes da interface, incluindo áreas gráficas.
- Como oferecer feedback útil quando o aplicativo expõe apenas uma região gráfica genérica.
- Como manter previsíveis os limites da tela e a movimentação em múltiplos monitores.

## Referências técnicas

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
