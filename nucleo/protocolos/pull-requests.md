# Pull requests

```
executor abre PR → CI → Lobo chama → Xandão decide → Lobo faz merge → Leo Dias colhe
                    ↑                      │
                    └── executor corrige ──┘ REPROVADO
        CONFLITO → Sergio Moro resolve → volta para o CI
```

- Uma missão, uma branch (`m-001-titulo`), uma worktree, um PR.
- Toda conversa sobre o código fica na thread do PR.
- O veredito é um comentário com evidências **e** um status no commit (`esquadrao/veredito`). Ele vale para aquele commit: código novo pede revisão nova.
- A conta do GitHub é a mesma para todos os agentes, e o GitHub não deixa aprovar o próprio PR. Por isso o status de commit, e não o botão "Approve".
- `esquadrao merge` confere tudo de novo na hora e só mescla o commit revisado.
- Quer que o GitHub também imponha? Marque `esquadrao/veredito` como status obrigatório na proteção da branch. Nesse caso os commits de estado (`NEXT_UP.md`, missões) também precisam ir por PR.
- PR aberto por gente de fora do esquadrão: o Xandão pode revisar, mas o merge é do humano.
