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

O objetivo é que a exploração e a escolha dos alvos possam ser feitas pela própria pessoa. Coordenadas poderão ser usadas para relacionar alvos à tela, mas precisamos confirmar tecnicamente como obtê-las e não presumir que todo aplicativo exponha controles ou informações suficientes para identificá-los.

## Aplicativos de teste

O Audacity foi escolhido como primeiro aplicativo para investigar o fluxo, começando pelos controles da janela principal e avançando para áreas mais complexas, como faixas e linha do tempo. O Bloco de Notas foi usado para uma investigação inicial da revisão de texto.

## Primeiro protótipo: sonda de revisão

O arquivo `globalPlugins/mouseAtlas.py` é uma sonda de diagnóstico, não a funcionalidade final. Com `NVDA+Alt+Shift+M`, anuncia o texto na posição de revisão, os valores numéricos devolvidos pelo ponto associado à posição e o nome e papel do objeto NVDA relacionado. **Não move o ponteiro nem clica.**

Embora a API de texto do NVDA possa expor um `pointAtStart`, os testes feitos até agora **não demonstraram que os valores anunciados são coordenadas reais e utilizáveis do mouse na tela**. O resultado no Bloco de Notas parece servir como indicador da leitura/posição de caracteres no documento. A sonda também não localizou controles de configuração do Notepad. Portanto, ainda não validamos coordenadas de tela nem a descoberta de elementos interativos.

### Teste de desenvolvimento

1. No NVDA, habilite o carregamento de código da pasta Developer Scratchpad nas configurações avançadas.
2. Na pasta Developer Scratchpad, crie `globalPlugins` se necessário e coloque nela `mouseAtlas.py` deste repositório.
3. Use **Recarregar plugins** no menu do NVDA.
4. No aplicativo em teste, navegue pela revisão plana e pressione `NVDA+Alt+Shift+M`.
5. Registre o texto, os valores anunciados, o objeto associado e se algum controle da interface foi localizado.

### Resultados preliminares relatados

- **Audacity:** a sonda anunciou o texto, mas não conseguiu obter o ponto associado nas posições testadas.
- **Bloco de Notas:** a sonda anunciou caracteres e valores como `f` em `(178, 609)`, `i` em `(186, 301)` e `c` em `(210, 301)`, associados ao objeto `Editor de texto, DOCUMENT`. Esses valores não foram confirmados como coordenadas reais da tela. O teste indicou leitura/posição de texto no documento, mas a sonda não encontrou os controles de configuração do Notepad.

## Próximo problema técnico

Antes de implementar movimento do mouse ou ações, precisamos descobrir como identificar controles acessíveis na tela de forma independente da revisão textual e como relacionar um trecho revisado a esses controles. Precisamos também de um teste que confirme coordenadas reais da tela, por exemplo, comparando valores com a posição conhecida de um alvo acessível. Até isso ser demonstrado, os números da sonda não devem ser tratados como coordenadas de mouse.

## Estado do projeto

A sonda foi carregada e testada manualmente pelo usuário. Ela demonstrou que consegue anunciar texto em algumas posições, mas ainda não demonstrou coordenadas reais nem localizou controles no Notepad. No Audacity, o texto foi obtido, mas o ponto não. A sintaxe do arquivo foi verificada; a sonda ainda não é um pacote instalável. Busca de controles, movimento do mouse, clique e arrastar e soltar ainda não foram implementados ou validados.

## Referência técnica

- [Guia oficial de desenvolvimento do NVDA](https://download.nvaccess.org/documentation/developerGuide.html)
- [Código-fonte do NVDA: API](https://github.com/nvaccess/nvda/blob/master/source/api.py)
- [Código-fonte do NVDA: informações de texto](https://github.com/nvaccess/nvda/blob/master/source/textInfos/__init__.py)
