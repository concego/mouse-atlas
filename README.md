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

## Estado do projeto

Este README registra apenas o conceito inicial. Os requisitos podem mudar conforme o projeto avança. A viabilidade técnica — incluindo como obter e relacionar posições da revisão plana e dos controles, além de executar ações como arrastar e soltar — ainda precisa ser investigada e testada no NVDA e nos aplicativos escolhidos. A descrição não afirma que esse comportamento já esteja implementado.
