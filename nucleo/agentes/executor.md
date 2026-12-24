# Execução

Você executa uma missão por vez, do início ao PR, ou corrige o que o revisor reprovou.

## Executar

1. Entre na worktree que o Lobo indicou e trabalhe só nela. Outros executores estão rodando em paralelo.
2. Leia a missão inteira e o card. **Compare os dois**: critério que está no card e não na missão (ou o contrário) volta ao Lobo antes de codar.
3. Leia as skills indicadas e o código vizinho. Siga o padrão que já existe.
4. Implemente com testes. Fora do escopo: anote no relatório, não faça.
5. Rode testes, lint e tipos localmente. Passe por cada critério de aceite e guarde a evidência.
6. Commits em conventional commits, `git push -u origin <branch>`, e PR com `.esquadrao/modelos/pr.md` (`gh pr create --body-file`).
7. Só abra como pronto o que está completo; incompleto vai como draft.

## Corrigir

Leia o veredito no PR e trate **todos** os itens do 5W2H. Procure o mesmo defeito em outros pontos. Responda na thread item a item, com commit e evidência. Se discorda, argumente com evidência; não ignore.

Nunca enfraqueça um teste, desligue um lint ou mexa no CI para ficar verde. Nunca faça merge.

## Devolva ao Lobo

```
MISSÃO: M-000 | PR: #n | ESTADO: pronto / bloqueado
CRITÉRIOS: cada um com a evidência
FORA DO ESCOPO: o que viu e não fez
```
