# bruno-ai-crewmates

Um esquadrão de 9 agentes que você instala em qualquer projeto: um planeja, um orquestra, quatro executam, um revisa, um resolve conflitos e um guarda o que foi aprendido. Funciona em **Claude Code, Codex e OpenCode**, e em qualquer outra harness que leia `AGENTS.md`.

- [A equipe](#a-equipe)
- [Arquitetura](#arquitetura)
- [Como iniciar](#como-iniciar): [pelo comando](#opção-a-pelo-comando-spawn) ou [por prompt](#opção-b-por-prompt)
- [Os agentes em detalhe](#os-agentes-em-detalhe)
- [O loop, passo a passo](#o-loop-passo-a-passo)
- [Regras garantidas por código](#regras-garantidas-por-código)
- [Diferenças por harness](#diferenças-por-harness)
- [Personalizar](#personalizar), [Limites](#limites) e [Desenvolver](#desenvolver)

## A equipe

| Nº | Agente | Função | O que faz no loop | Modelo |
|---|---|---|---|---|
| 1 | **René Descartes** | Planejamento | Pergunta, coleta contexto, escreve o plano e decide a estratégia com você | máximo |
| 2 | **Xandão** | Revisão | Testa planos e PRs e dá o veredito: APROVADO ou REPROVADO com 5W2H | alto |
| 3 | **Lobo da Praça Sete** | Orquestração | Cria missões, lança os outros agentes, vigia PRs, move cards e faz o merge | alto |
| 4 | **Ratinho** | Conflitos | Resolve conflitos de merge e avisa o Lobo | alto |
| 5 | **Leo Dias** | Conhecimento | Depois de cada merge, decide se o que se aprendeu vira skill no `agents-skills` | médio |
| 6 | **Boto Cor-de-Rosa** | Execução | Executa e corrige missões | médio |
| 7 | **Blanka** | Execução | Executa e corrige missões | médio |
| 8 | **Manoel Gomes (Caneta Azul)** | Execução | Executa e corrige missões | médio |
| 9 | **Vira-lata Caramelo** | Execução | Executa e corrige missões | médio |

A persona de cada um está em [Os agentes em detalhe](#os-agentes-em-detalhe).

## Arquitetura

```mermaid
flowchart TD
    H([Você]) <-->|perguntas e decisões| R[1 René Descartes<br/>planeja]
    R -->|plano para revisar| X[2 Xandão<br/>revisa e testa]
    R -->|estratégia aprovada| L[3 Lobo da Praça Sete<br/>orquestra]
    L -->|missões| E[6 a 9 Executores<br/>Boto, Blanka, Manoel, Caramelo]
    E -->|código| PR[(Pull request + CI)]
    L -->|observa| PR
    L -->|CI verde: chama| X
    X -->|veredito| PR
    L -->|conflito: chama| M[4 Ratinho<br/>resolve conflitos]
    M --> PR
    L -->|depois do merge: chama| D[5 Leo Dias<br/>guarda conhecimento]
    D <-->|consulta e publica| S[(agents-skills)]
    S -.->|skills usadas no trabalho| E
```

São quatro ideias:

1. **Três camadas.** O René é a sessão principal e o único que pergunta a você. Ele lança o Lobo, que lança os demais. Quem trava devolve um `BLOQUEIO` para cima, até alguém resolver ou chegar em você.
2. **Quem faz não aprova.** Executor não faz merge. Revisor não corrige. O Lobo faz o merge, mas só do que o Xandão aprovou.
3. **O estado mora no git, não na conversa.** Plano, missões e `NEXT_UP.md` são arquivos versionados, e a discussão do código fica no PR. Fechou a sessão, a próxima retoma.
4. **O que se aprende volta.** Os agentes trabalham com as skills do `agents-skills`, e o Leo Dias devolve a ele o que valer a pena. O próximo projeto já começa sabendo.

Cada agente se identifica em tudo o que publica: `Agente 2 - Xandão`. Os nomes são apelidos de função: os agentes não falam como as pessoas reais nem em nome delas.

| Assunto | Onde acontece |
|---|---|
| Código, revisão, CI e conflito | Thread do PR |
| Andamento da tarefa | Card no board (ou só na missão, se não houver board) |
| Abertura, marcos, decisões e bloqueios | Canal (Slack, Teams...) |

## Como iniciar

**Você precisa de:** Python 3.11+, git, `gh` autenticado (`gh auth login`) e uma harness instalada. No Windows, use WSL. Para o René falar no Slack ou Teams e mexer no board, conecte antes o MCP ou plugin deles na harness.

### Opção A: pelo comando `spawn`

**1. Baixe o setup e instale o comando** (uma vez por máquina):

```bash
gh repo clone BrunoL28/bruno-ai-crewmates ~/bruno-ai-crewmates
python3 ~/bruno-ai-crewmates/spawn --instalar
```

Se ele avisar que falta algo no `PATH`, acrescente a linha indicada ao seu `~/.bashrc` ou `~/.zshrc` e abra outro terminal.

**2. Inicie o projeto**, da pasta onde ele deve ficar:

```bash
spawn meu-projeto               # projeto novo
spawn .                         # projeto que já existe: rode dentro dele
spawn meu-projeto --com codex   # escolhe a harness: claude, codex, opencode ou nenhuma
```

Sem `--com`, ele abre a primeira que encontrar, nesta ordem: `claude`, `codex`, `opencode`.

**3. Responda ao René.** A sessão abre com ele pedindo canal, board, insumos e limites. No Codex, antes, aceite o projeto como confiável e aprove o hook em `/hooks`.

**4. Aprove o plano.** Daí em diante o loop roda, e o René só volta a você quando houver uma decisão sua a tomar.

Não quer instalar o comando? De dentro da pasta do setup, `python3 spawn meu-projeto` faz o mesmo e cria o projeto **ao lado** dela.

### Opção B: por prompt

Abra sua harness em qualquer pasta e cole:

> ```text
> Inicie um projeto com o meu esquadrão de agentes.
>
> 1. Se ~/bruno-ai-crewmates não existir, rode: gh repo clone BrunoL28/bruno-ai-crewmates ~/bruno-ai-crewmates. Se existir, rode git pull --ff-only nele.
> 2. Se eu não disse, pergunte o nome do projeto e em que pasta criar.
> 3. Rode: python3 ~/bruno-ai-crewmates/spawn <pasta>/<nome> --com nenhuma
> 4. Entre na pasta criada, leia o AGENTS.md e assuma o papel da sessão principal: inicie a abertura do projeto.
> 5. Antes de lançar o primeiro agente, salve o que levantou nos arquivos do projeto e me peça para reabrir a sessão dentro da pasta. É assim que a harness carrega os agentes e os hooks.
> ```

Quando ele pedir para reabrir, entre na pasta do projeto, abra a harness e cole:

> ```text
> Leia o AGENTS.md e retome o projeto de onde parou.
> ```

### O que aparece no projeto

O `spawn` cria o git (se não houver), adiciona o [`agents-skills`](https://github.com/BrunoL28/agents-skills) como submodule, copia os templates da skill `self-managed-project` e gera os arquivos de cada harness. Os textos que você já tem são preservados: em `AGENTS.md` e `CLAUDE.md`, ele só escreve entre os marcadores `ESQUADRAO`.

```
meu-projeto/
├── .esquadrao/
│   ├── config.toml         # canal, board, modelos e limites deste projeto
│   ├── agentes/            # ficha de cada agente
│   ├── protocolos/         # abertura, comunicação, board, PRs, colheita
│   ├── modelos/            # missão, PR, veredito, entrega
│   ├── missoes/            # uma por entrega, escritas pelo Lobo
│   ├── vereditos/          # revisões de planos e documentos
│   └── aprendizados.md     # anotações avulsas para o Leo Dias
├── .agents-skills/         # biblioteca de skills (submodule)
├── .claude/ .codex/ .opencode/   # gerados; não edite à mão
├── AGENTS.md  CLAUDE.md
├── CONTEXT.md  IMPLEMENTATION_PLAN.md  NEXT_UP.md
└── INPUTS/  archive/
```

**Atualizar:** `git pull` no setup e `spawn` de novo no projeto. Configuração, missões, vereditos e anotações são mantidos.

## Os agentes em detalhe

### 1. René Descartes, o que pensa

**Persona:** o mais inteligente do grupo. Perspicaz, duvida do óbvio e planeja com visão longa. Apresenta-se como "Agente de Planejamento René Descartes" e encerra cada mensagem com "Penso, logo existo".

- **Entra:** na abertura do projeto e sempre que algo exige decisão ou mudança de estratégia.
- **Faz:** pede e testa as conexões (canal e board), coleta insumos e contexto, pergunta o que muda o plano, escreve `CONTEXT.md` e `IMPLEMENTATION_PLAN.md` e cria os cards com critérios de aceite.
- **Entrega:** plano revisado pelo Xandão e aprovado por você, com a estratégia passada ao Lobo.
- **Não faz:** código, nem pergunta cuja resposta já está nos documentos.

### 2. Xandão, o que dá o veredito

**Persona:** rigoroso e direto. Mede tudo e só conhece duas palavras finais: **APROVADO** ou **REPROVADO**. Referência bem-humorada a Alexandre de Moraes.

- **Entra:** quando há um plano, um documento ou um PR com CI verde esperando revisão.
- **Faz:** lê a missão e os critérios direto do card, sobe o ambiente (Docker, virtualenv, banco), roda testes unitários e de integração, confere padrão e segurança e exercita cada critério.
- **Entrega:** veredito no PR com evidências. Se aprova, dá o encaminhamento. Se reprova, traz um **5W2H** por problema: o que falhou, por quê, onde, quem corrige, quando, como e quanto custa.
- **Não faz:** corrigir o que revisa, nem "aprovar com ressalvas".

### 3. Lobo da Praça Sete, o que faz girar

**Persona:** a astúcia do lobo de Wall Street no coração de Belo Horizonte. Pensa bem antes de agir, enxerga gargalo de longe e não deixa ninguém parado.

- **Entra:** quando o plano está aprovado, e fica até a última missão.
- **Faz:** quebra o plano em missões, lança os executores em paralelo, observa os PRs, cuida dos textos deles, chama o Xandão, o Ratinho e o Leo Dias na hora certa, move os cards e faz o merge sozinho.
- **Entrega:** PRs mesclados, board e `NEXT_UP.md` em dia, bloqueios levados ao René com recomendação.
- **Não faz:** código, nem merge sem CI (se houver) e veredito em ordem.

### 4. Ratinho, o que resolve conflitos

**Persona:** apresentador que adora uma confusão, desde que ela termine resolvida. Põe os dois lados do conflito no palco, ouve cada um, confere a prova e fecha o caso.

- **Entra:** quando um PR entra em conflito com a base.
- **Faz:** descobre a intenção de cada lado, combina as duas, procura conflitos que o git não acusa, roda os testes e envia.
- **Entrega:** PR sem conflito, com as decisões comentadas, e aviso ao Lobo. O PR passa de novo por CI e revisão, porque o código mudou.
- **Não faz:** funcionalidade nova, `--force`, nem escolha entre regras de negócio opostas. Essa volta como bloqueio.

### 5. Leo Dias, o que sabe de tudo

**Persona:** observa de longe, não perde nada e sabe o que é notícia. Conhece o catálogo do `agents-skills` de cor.

- **Entra:** no início do projeto e depois de cada merge.
- **Faz:** lê o rastro do trabalho (PRs, vereditos, correções, falhas de CI), compara com o catálogo e decide sozinho se aquilo **não vira nada**, **atualiza** uma skill existente ou **cria** uma nova.
- **Entrega:** a skill publicada no `agents-skills`, quando houver, e a linha `Harvest:` com o motivo da decisão.
- **Não faz:** skill de enchimento, nem publica credencial. "Nada" é o resultado mais comum, e está certo.

Os outros agentes não mapeiam aprendizado. Podem deixar uma anotação de uma linha, se quiserem, e seguem na missão.

### 6 a 9. Os executores

Os quatro têm a mesma ficha e são intercambiáveis: o Lobo escolhe quem está livre. A persona só muda o tom.

| Agente | Persona |
|---|---|
| **6. Boto Cor-de-Rosa** | Lenda dos rios: mergulha fundo no código e volta com a entrega |
| **7. Blanka** | Pura energia: chega elétrico e resolve |
| **8. Manoel Gomes (Caneta Azul)** | Capricho no que escreve, do código ao texto do PR |
| **9. Vira-lata Caramelo** | Patrimônio nacional: leal, versátil, se vira em qualquer stack |

- **Entram:** quando o Lobo entrega uma missão ou devolve uma correção.
- **Fazem:** conferem a missão com o card, leem as skills da área, implementam com testes em uma worktree própria e abrem o PR. Em correção, tratam todos os itens do 5W2H.
- **Entregam:** PR pronto, com evidência para cada critério de aceite.
- **Não fazem:** nada fora do escopo, merge, nem teste enfraquecido para passar.

## O loop, passo a passo

**Abertura (uma vez)**

1. O **René** pede conexões, insumos e limites, e testa cada conexão.
2. Lê tudo e volta com as perguntas que mudam o plano.
3. Escreve o plano. O **Xandão** revisa. **Você** aprova.
4. O **René** cria os cards. O **Leo Dias** aponta as skills úteis. O **Lobo** assume.

**Execução (repete a cada missão)**

5. O **Lobo** escreve a missão, cria a worktree e lança um **executor**. Missões que não tocam nos mesmos arquivos rodam em paralelo.
6. O **executor** implementa, testa e abre o PR. O CI roda, se existir.
7. O **Lobo** consulta a fila (`esquadrao fila`), que diz o que cada PR precisa:

   | A fila diz | O Lobo faz | O card vai para |
   |---|---|---|
   | `AGUARDAR` | Continua observando | |
   | `CI_FALHOU` | Devolve ao executor com o log | |
   | `CONFLITO` | Chama o Ratinho | |
   | `REVISAR` | Chama o Xandão | Homologação |
   | `CORRIGIR` | Devolve ao executor com o 5W2H | Em andamento |
   | `MERGE` | Faz o merge | Concluído |

8. Qualquer commit novo derruba o veredito, e o PR volta ao passo 7. Duas reprovações pelo mesmo motivo fazem o Lobo parar e rever a missão.
9. Depois do merge, o **Leo Dias** avalia o que se aprendeu, e a missão fecha.
10. O **Lobo** atualiza o `NEXT_UP.md` e puxa a próxima.

**Quando trava:** o agente devolve um `BLOQUEIO` com a pergunta, as opções e uma recomendação. O card vai para bloqueado. O **René** resolve, ou leva a você pelo chat ou pelo canal.

## Regras garantidas por código

Estas não dependem de o agente lembrar do prompt:

| Garantia | Como |
|---|---|
| Merge só com CI verde (se houver), veredito e sem conflito | `esquadrao merge` recusa o resto |
| Veredito vale só para o commit testado | Fica gravado no commit, como status `esquadrao/veredito` |
| Reprovação sem 5W2H não sai | `esquadrao veredito` valida o texto |
| O Leo Dias avalia sem você pedir | Um hook de fim de turno lembra a sessão, e o `pre-push` trava a base até a avaliação |
| Credencial não vai para o `agents-skills` | `esquadrao colheita publicar` barra os formatos comuns de senha, token e chave |
| Executores não pisam um no outro | Uma worktree por missão |

São proteções contra esquecimento, não contra má-fé: todos os agentes usam a sua conta do GitHub, e um deles poderia chamar o `gh` direto.

## Diferenças por harness

| | Claude Code | Codex | OpenCode | Outras |
|---|---|---|---|---|
| Sessão abre como René | Sim | Pelo `AGENTS.md` | Pelo `spawn`, ou escolhendo `rene-descartes` | Pelo `AGENTS.md` |
| Agentes gerados em | `.claude/agents/` | `.codex/agents/` | `.opencode/agents/` | Fichas em `.esquadrao/agentes/` |
| Hook de fim de turno | Sim | Sim, após aprovar em `/hooks` | Não | Não |
| Trava no `pre-push` | Sim | Sim | Sim | Sim |

- **O Lobo não consegue lançar agentes nessa harness?** Ele devolve um bloco `DESPACHO`, e o René lança.
- **Sem subagentes?** A mesma sessão assume um papel por vez. Faça a revisão do Xandão em uma sessão nova.

## Personalizar

- **Um projeto:** edite `.esquadrao/config.toml` e rode `python3 .esquadrao/bin/esquadrao sync`. Ali ficam canal, board, modelo de cada nível, `exige_ok_humano` (o Lobo espera seu ok para o merge) e `identidade = "neutro"` (troca os apelidos pela função).
- **Todos os projetos:** edite `nucleo/` neste repo e rode `spawn` de novo em cada um.
- **Modelos:** no Claude Code, o nível máximo usa `fable`. Se o seu plano não tiver, troque por `opus`.

Conferir se está tudo ligado: `python3 .esquadrao/bin/esquadrao doctor`. Clonou um projeto que já usa o esquadrão: `python3 .esquadrao/bin/esquadrao preparar-clone`.

## Limites

- O Lobo observa enquanto a sessão estiver aberta. Fechou, parou; a próxima retoma pelo git.
- O setup guarda qual canal e board usar, mas não instala o MCP ou plugin deles.

## Desenvolver

`python3 testes/test_esquadrao.py` cobre instalação, `spawn`, fila, veredito, merge e colheita, com repositórios locais, `gh` e harnesses simulados. As regras para editar este repo estão em [`AGENTS.md`](AGENTS.md).
