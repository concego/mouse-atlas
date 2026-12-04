# Mouse Atlas

**Mouse Atlas** é um projeto de addon para NVDA que explora maneiras de tornar o uso do mouse mais acessível, especialmente em interfaces em que a pessoa precisa localizar alvos sem depender de outra pessoa para mapear a tela.

## Conceito inicial

A ideia é relacionar a revisão plana do NVDA — que permite explorar e ler o conteúdo apresentado na tela — com a localização de elementos interativos por coordenadas.

Fluxo desejado, ainda sujeito a mudanças:

1. A pessoa navega pela tela usando a revisão plana e posiciona o cursor de revisão sobre um trecho de interesse.
2. Aciona um comando para procurar elementos interativos próximos desse trecho, como botões, links ou outros controles clicáveis.
3. O addon apresenta os candidatos numa lista acessível, com as informações disponíveis, como nome e tipo.
4. A pessoa escolhe um candidato e o addon move o ponteiro do mouse até uma posição útil desse elemento.
5. O clique, se desejado, é feito separadamente. O addon não clica automaticamente no candidato.

Além de clicar, o addon deverá explorar formas acessíveis de **arrastar e soltar elementos**. Como conceito, isso pode envolver escolher um alvo de origem, iniciar o arraste, navegar até um destino e concluir a soltura por comandos acessíveis. Os comandos e o fluxo exatos ainda precisam ser definidos e testados.

O objetivo é que a exploração e a escolha dos alvos possam ser feitas pela própria pessoa. Coordenadas ajudam a relacionar o conteúdo explorado com a posição dos elementos na tela, mas não se pressupõe que todo aplicativo exponha controles ou informações suficientes para identificá-los.

## Primeiro caso de teste

O Audacity foi escolhido como primeiro aplicativo para investigar o fluxo, começando pelos controles da janela principal e avançando para áreas mais complexas, como faixas e linha do tempo. O Bloco de Notas está sendo usado como tela simples de referência para validar a leitura de coordenadas antes de voltar ao Audacity.

## Primeiro protótipo: sonda de posição

O NVDA oferece acesso à posição atual da revisão por `api.getReviewPosition()`. A posição de texto também pode fornecer um ponto na tela por `pointAtStart`, calculado a partir dos retângulos do texto quando disponíveis. Essa informação pode não estar disponível em todos os aplicativos ou modos de revisão.

O arquivo `globalPlugins/mouseAtlas.py` é uma sonda de diagnóstico, não a funcionalidade final. Com o comando `NVDA+Alt+Shift+M`, ela anuncia o trecho sob revisão, o ponto retornado e o nome e papel do objeto NVDA associado. **Não move o ponteiro nem clica.**

### Teste de desenvolvimento

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e coloque nela `mouseAtlas.py` deste repositório.
3. Use **Recarregar plugins** no menu do NVDA.
4. No aplicativo em teste, navegue pela revisão plana até trechos diferentes e pressione `NVDA+Alt+Shift+M`.
5. Registre o texto, as coordenadas e o objeto anunciado. Esse teste verifica apenas a leitura da posição; não valida a identificação de controles interativos.

### Resultados preliminares relatados

- **Audacity:** a sonda anunciou o texto, mas não conseguiu obter coordenadas para a posição testada.
- **Bloco de Notas:** foram relatados `f` em `(178, 609)`, `i` em `(186, 301)` e `c` em `(210, 301)`, todos associados ao objeto `Editor de texto, DOCUMENT`. Nos dois últimos resultados, o valor vertical foi igual e o horizontal mudou. Isso é uma evidência preliminar de que a posição pode acompanhar a revisão nessa tela; ainda não comprova precisão de pixel para cada caractere nem explica a diferença vertical do primeiro resultado.

## Estado do projeto

O protótipo foi carregado e testado manualmente pelo usuário no Bloco de Notas; no Audacity, o texto foi obtido, mas não as coordenadas. A sintaxe do arquivo foi verificada, mas a sonda ainda não é um pacote instalável e os resultados precisam de mais testes. Ainda não foi implementada nem validada a busca de controles próximos, nem o movimento do mouse, clique ou arrastar e soltar.

## Referência técnica

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Código-fonte do NVDA: API](https://github.com/nvaccess/nvda/blob/master/source/api.py)
- [Código-fonte do NVDA: informações de texto](https://github.com/nvaccess/nvda/blob/master/source/textInfos/__init__.py)
