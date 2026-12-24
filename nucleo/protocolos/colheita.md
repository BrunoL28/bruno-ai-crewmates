# Colheita de aprendizados

Dono: Leo Dias, do garimpo à publicação. Instrução no fim da missão é fácil de esquecer; por isso:

1. **Um dono dedicado.** O Leo Dias é lançado a cada merge, com contexto limpo, e lê o rastro do trabalho (PR, vereditos, commits, CI). Os outros agentes não mapeiam nada; podem deixar uma anotação com `esquadrao aprendi`, se quiserem.
2. **Trava.** `esquadrao merge` marca a missão como concluída com colheita pendente. Enquanto estiver assim, o hook de fim de turno (Claude Code e Codex) lembra a sessão principal, e o hook `pre-push` recusa push para a base em qualquer harness.

A trava exige que o Leo Dias **olhe e decida**, não que publique. "Nada a colher" fecha a missão do mesmo jeito.

## Passo a passo

```bash
E=".esquadrao/bin/esquadrao"
python3 $E colheita status                       # o que falta
python3 $E colheita catalogo                     # o que já existe
python3 $E colheita preparar                     # submodule em main, atualizado
# edite .agents-skills/.agents/skills/<nome>/SKILL.md
python3 $E colheita publicar -m "feat: skill <nome> — <resumo>"
python3 $E colheita resolver A-1a2b3c --skill <nome>
python3 $E colheita resolver A-4d5e6f --descartar "só vale para o schema deste cliente"
python3 $E colheita fechar M-001 --linha "Harvest: <nome> (new) — agents-skills <sha>"
```

`publicar` barra credenciais (e `termos_proibidos`, se houver), roda o lint e o catálogo do próprio agents-skills, faz commit e push para `main`. Recusa qualquer mudança em `self-managed-project`. Sem permissão de push, o commit fica local e a colheita continua aberta: isso é um bloqueio, não um detalhe.

A busca reconhece os formatos comuns de credencial, não todos. Releia o diff procurando senha, token, chave ou URL com credencial embutida.

## O que vira skill

| Vira | Não vira |
|---|---|
| Padrão não documentado de biblioteca ou API | Regra de negócio do cliente |
| Mensagem de erro com causa que não é óbvia | Erro de digitação |
| Limite de ambiente, CI ou plataforma | Decisão que só faz sentido aqui |
| Sequência que será repetida | O que já está na primeira página da documentação |

Nada a colher também se registra: `--linha "Harvest: nothing — <motivo>"`.
