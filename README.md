# Mouse Atlas

**Mouse Atlas** é um addon em desenvolvimento para NVDA, voltado à exploração acessível da tela por meio do ponteiro do mouse, inclusive em interfaces gráficas que não oferecem texto navegável.

## Direção atual

A pessoa move o ponteiro pela tela usando comandos de teclado e ouve o conteúdo e as informações de acessibilidade que o NVDA consegue obter nos pontos percorridos. A navegação não depende de texto nem de alguém preparar um mapa de coordenadas.

A proposta inicial dos comandos direcionais é:

- `NVDA+Alt+Numpad 4`: mover o ponteiro para a esquerda;
- `NVDA+Alt+Numpad 6`: mover para a direita;
- `NVDA+Alt+Numpad 8`: mover para cima;
- `NVDA+Alt+Numpad 2`: mover para baixo.

O protótipo atual usa passos de 10 pixels, um valor provisório para o primeiro teste. Cada movimento chama o processamento de mouse do NVDA para consultar o objeto sob o ponteiro e aproveitar o anúncio de conteúdo que o NVDA já faz quando ele muda. Os resultados dependem do que o aplicativo expõe: uma área gráfica inteira representada como um único objeto pode não revelar seus alvos internos.

O Mouse Atlas não implementa cliques. A ideia é aproveitar os comandos nativos do NVDA para clique esquerdo/direito e para travar/liberar botões ao arrastar.

## Primeiro caso de teste

O Audacity é o primeiro aplicativo de teste, especialmente suas áreas gráficas, como faixas e linha do tempo. O objetivo inicial é observar o que o NVDA anuncia quando o ponteiro é movido por elas e se o conteúdo anunciado muda de forma útil.

## Protótipo

O arquivo `globalPlugins/mouseAtlas.py` contém um protótipo experimental de movimento direcional do ponteiro e processamento do objeto sob ele. Ele substitui o experimento anterior baseado em posição de texto, que não corresponde ao objetivo atual.

### Teste pelo Developer Scratchpad

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e coloque nela `mouseAtlas.py` deste repositório.
3. Use **Recarregar plugins** no menu do NVDA.
4. No Audacity, pressione `NVDA+Alt+Numpad 4`, `6`, `8` ou `2` para deslocar o ponteiro em passos de 10 pixels.
5. Observe e relate o que o NVDA anuncia ao atravessar controles, faixas e linha do tempo.

O protótipo só move o ponteiro e aciona a consulta/anúncio do NVDA; não clica nem arrasta por conta própria. Ainda não foi executado nem validado pelo usuário. O passo de 10 pixels, as combinações de teclas e o comportamento em telas com múltiplos monitores também precisam de teste.

## Próximos pontos a investigar

- Se os gestos funcionam sem conflitar com os comandos de navegação do NVDA.
- Se o deslocamento de 10 pixels é útil ou se precisamos de passos finos e grossos ajustáveis.
- O que o NVDA anuncia ao percorrer diferentes partes do Audacity.
- Como oferecer feedback útil quando o aplicativo expõe apenas uma região gráfica genérica.
- Como manter previsíveis os limites da tela e a movimentação em múltiplos monitores.

## Referências técnicas

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Código-fonte do NVDA: tratamento e rastreamento do mouse](https://github.com/nvaccess/nvda/blob/master/source/mouseHandler.py)
- [Código-fonte do NVDA: objetos acessíveis](https://github.com/nvaccess/nvda/blob/master/source/NVDAObjects/__init__.py)
- [Referência de comandos do NVDA](https://download.nvaccess.org/documentation/keyCommands.html)
