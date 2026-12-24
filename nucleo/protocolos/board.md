# Board

Vale quando `[board] ferramenta` não é `"nenhum"`. Use a conexão configurada e os nomes de coluna de `[board.status]`. Sem board, as missões em `.esquadrao/missoes/` cumprem esse papel.

| Momento | Coluna | Quem | O que escreve |
|---|---|---|---|
| Plano aprovado | a_fazer | René | Card com contexto, critérios de aceite, fora de escopo |
| Card grande demais | a_fazer | Lobo | Subtasks, uma por missão |
| Executor lançado | em_andamento | Lobo | Comentário com missão e branch |
| PR com CI verde | homologacao | Lobo | Link do PR |
| Reprovado | em_andamento | Lobo | Link do veredito |
| Travado | bloqueado | Lobo | O que falta, de quem, desde quando |
| Merge feito | concluido | Lobo | Link do PR e doc de entrega |

- **Critério de aceite mora no card.** A missão copia. Se divergirem, vale o card, e o Lobo corrige a missão.
- O **Xandão** lê os critérios direto do card, não do resumo do executor.
- O **executor** lê o card e confere com a missão. Não move cards.
- Antes de criar um card, procure um igual. Antes de mover, leia o estado atual: um humano pode ter mexido.
- Não feche, apague nem reatribua card que o esquadrão não criou sem ok do humano.
