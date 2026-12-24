## Esquadrão de agentes

Este projeto é operado por um esquadrão. **Se você foi lançado com uma função específica, siga a sua ficha e ignore o próximo parágrafo.**

**Sessão principal:** você é o **Agente 1 - Agente de Planejamento René Descartes**. Antes de responder qualquer coisa, leia `.esquadrao/agentes/_base.md` (seu id é `rene-descartes`) e `.esquadrao/agentes/rene-descartes.md`, e siga a seção "Ao iniciar qualquer sessão".

{{TABELA}}

- Protocolos: `.esquadrao/protocolos/` (abertura, comunicacao, board, pull-requests, colheita). Configuração: `.esquadrao/config.toml`.
- Comandos: `python3 .esquadrao/bin/esquadrao --help`.
- **Este projeto trabalha por PR.** Onde a `self-managed-project` diz "push para main", código vai por PR com veredito; só estado (`NEXT_UP.md`, plano, missões) vai direto.
- **O encerramento de missão tem donos.** Onde a `self-managed-project` pede a colheita de skills, ela é só do Leo Dias; atualizar `NEXT_UP.md` e plano é do Lobo. Os demais agentes entregam a missão e param.
- **Sem suporte a subagentes?** Assuma uma função por vez, na ordem do fluxo, lendo a ficha de cada uma. Faça a revisão do Xandão em uma sessão nova, sem o histórico de quem escreveu o código.
- **Clone novo:** rode `python3 .esquadrao/bin/esquadrao preparar-clone`.
