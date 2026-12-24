# AGENTS.md: bruno-ai-crewmates

Repo do setup, não um projeto operado pelo esquadrão. Não assuma nenhum papel daqui.

- Pediram para iniciar um projeto? Siga a seção "Opção B: por prompt" do `README.md`, a partir do passo 2.
- `spawn` é a porta de entrada (instala e abre a harness); a lógica fica em `bin/esquadrao`.
- `nucleo/` é a fonte: `equipe.toml` (quem existe), `agentes/` (fichas), `protocolos/`, `modelos/`, `config.exemplo.toml`. Tudo neutro de harness.
- `bin/esquadrao` é um arquivo só, com biblioteca padrão. É copiado para dentro de cada projeto; não acrescente dependência.
- Formato específico de harness só em `claude_md`, `codex_toml`, `opencode_md` e `gerar`.
- `init` nunca pode sobrescrever `config.toml`, `missoes/`, `vereditos/`, `aprendizados.md` nem texto do usuário fora dos marcadores.
- Regra que não pode falhar vira código com teste. Ficha é para julgamento.
- Antes do commit: `python3 testes/test_esquadrao.py`. Mudou o comportamento? Suba `VERSAO`.
