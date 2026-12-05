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

O arquivo `globalPlugins/mouseAtlas.py` contém o protótipo experimental de navegação direcional. Os comandos cardinais e o anúncio de coordenadas foram testados pelo usuário. Os comandos diagonais foram tentados, mas **não moveram o ponteiro no teste relatado**; a causa ainda não foi determinada.

A versão atual adiciona uma confirmação falada somente aos comandos diagonais: se o atalho chegar ao addon, ela anuncia a direção e as coordenadas efetivamente lidas depois da tentativa; se a posição não mudar, anuncia que o ponteiro ficou parado. Isso serve para distinguir se o atalho foi recebido e se o movimento foi bloqueado ou não ocorreu. A confirmação é temporária para diagnóstico e pode falar por cima do anúncio normal do NVDA.

### Teste pelo Developer Scratchpad

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e substitua `mouseAtlas.py` pela versão mais recente deste repositório.
3. Use **Recarregar plugins** no menu do NVDA.
4. Posicione o ponteiro longe das bordas e pressione uma combinação diagonal, por exemplo `NVDA+Alt+Numpad 7`.
5. Confira se o NVDA anuncia “Noroeste” com novos valores de X e Y, ou se anuncia que o ponteiro não se moveu.
6. Repita para `Numpad 9`, `Numpad 1` e `Numpad 3`.

O protótipo não clica nem arrasta por conta própria. O passo de 10 pixels, a captura dos atalhos e o comportamento em telas com múltiplos monitores ainda precisam de validação.

## Próximos pontos a investigar

- Determinar por que os comandos diagonais anteriores não moveram o ponteiro.
- Verificar se cada gesto diagonal é capturado pelo NVDA e se as coordenadas X e Y mudam.
- Confirmar se o passo de 10 pixels por eixo é adequado.
- Observar o que o Audacity anuncia ao percorrer suas áreas gráficas.
- Como manter previsíveis os limites da tela e a movimentação em múltiplos monitores.

## Referências técnicas

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
