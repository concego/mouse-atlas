# Harness do Mouse Atlas

Registro de trabalho do projeto. Este documento fica no repositório, fora das releases de uso; só entra em release de backup.

## Regras combinadas

- Ideias e discordâncias são bem-vindas, desde que acompanhadas de argumentos.
- Qualquer alteração precisa da aprovação de Anderson antes da execução.
- Registrar o que funciona e o que não funciona para orientar tentativas futuras.
- Testes locais no PC de Anderson são enviados como comandos exatos de PowerShell; comandos compostos são separados por `;`.
- Documentos do harness não entram nas releases de uso, apenas na release de backup.

## Tentativas

### 2026-12-11 — Movimento com aceleração por repetição

Problema: o passo fixo de 10 px preserva precisão, mas exige comandos demais para atravessar áreas grandes da tela.

Hipótese aprovada por Anderson: manter 10 px no início, acelerar para 20, 40 e no máximo 80 px ao repetir a mesma direção rapidamente, e voltar para 10 px após pausa ou mudança de direção. A alternativa de criar um atalho separado para passo grande foi descartada nesta tentativa para não exigir outro comando nem ocupar uma tecla.

Implementação: versão 0.2.5 validada por Anderson e enviada à `main` no commit `76950da`, com aprovação dele. Release preparada como prévia `v0.2.5-alpha`.

Resultado automatizado: 4 testes de movimento aprovados, cobrindo aceleração em estágios, pausa, mudança de direção e diagonal. Build do pacote 0.2.5 concluído e conteúdo conferido sem documentos do harness nem testes.
Resultado no NVDA real: funcionou. Anderson relatou em 11/12/2026 que ficou mais responsivo e bem mais eficiente para uso diário.
