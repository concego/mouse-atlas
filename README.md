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

O Audacity foi escolhido como primeiro aplicativo para investigar o fluxo, começando pelos controles da janela principal e avançando para áreas mais complexas, como faixas e linha do tempo.

## Primeiro protótipo: sonda de posição

O NVDA oferece acesso à posição atual da revisão por `api.getReviewPosition()`. A posição de texto também pode fornecer um ponto na tela por `pointAtStart`, calculado a partir dos retângulos do texto quando disponíveis. Essa informação pode não estar disponível em todos os aplicativos ou modos de revisão, então precisa ser testada no contexto real.

O arquivo `globalPlugins/mouseAtlas.py` é uma sonda de diagnóstico, não a funcionalidade final. Com o comando `NVDA+Alt+Shift+M`, ela anuncia o trecho sob revisão, o ponto retornado e o nome e papel do objeto NVDA associado. **Não move o ponteiro nem clica.**

### Teste de desenvolvimento

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e coloque nela `mouseAtlas.py` deste repositório.
3. Use **Recarregar plugins** no menu do NVDA.
4. No Audacity, navegue pela revisão plana até um trecho e pressione `NVDA+Alt+Shift+M`.

Registre o que o NVDA anuncia e se o ponto muda ao navegar entre trechos diferentes. Se disser que não foi possível obter a posição, registre também isso. Esse teste verifica apenas a leitura da posição; não valida ainda a identificação de controles interativos.

## Estado do projeto

Este README registra o conceito e o primeiro experimento. Os requisitos podem mudar conforme o projeto avança. A implementação ainda não foi testada no NVDA ou no Audacity, e a sonda não é um pacote instalável. A relação entre texto, coordenadas e elementos clicáveis, assim como ações de clique e arrastar e soltar, ainda precisa ser investigada e validada.

## Referência técnica

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Código-fonte do NVDA: API](https://github.com/nvaccess/nvda/blob/master/source/api.py)
- [Código-fonte do NVDA: informações de texto](https://github.com/nvaccess/nvda/blob/master/source/textInfos/__init__.py)
