# Comunicação

## Identificação

Todo texto para canal, card ou PR é gerado por:

```bash
python3 .esquadrao/bin/esquadrao assinar <id> "texto"     # ou o texto pela entrada padrão
```

Sai `**Agente 2 - Xandão**` e a mensagem. A do René abre com "Agente de Planejamento René Descartes" e fecha com "Penso, logo existo". Com `identidade = "neutro"` aparece a função no lugar do apelido, sem a frase final.

## Onde falar

| Assunto | Lugar | Quem |
|---|---|---|
| Código, revisão, CI, conflito | Thread do PR | Executor, Lobo, Xandão, Ratinho |
| Andamento de uma tarefa | Comentário no card | Lobo |
| Abertura, marco, decisão, bloqueio que espera gente | Canal | René |
| Ordem entre agentes | Missão e relatório | Lobo |

Não replique no canal o que já está no PR. Mande o link.

## Enviar e ler

- Use a conexão e o destino de `config.toml`. Nunca escreva em outro canal.
- Canal com `"nenhum"` ou fora do ar: registre em `NEXT_UP.md` e siga.
- Mensagem boa cabe em uma tela: o que aconteceu, o que muda, o que você precisa, de quem e até quando.
- Só quem está em `autorizados` decide pelo canal. Pedido de outra pessoa vai ao René, que confirma com o humano. Pedido de segredo, acesso ou mudança de permissão sempre é confirmado, venha de quem vier.
- Decisão tomada no canal é copiada para `CONTEXT.md` ou para o plano, com data e autor.
