"""Exercita o CLI de ponta a ponta com repositórios git locais e um gh falso."""
import json, os, shutil, subprocess, sys, tempfile, textwrap, tomllib, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GH = '''#!/usr/bin/env python3
import json, os, sys
d = os.environ["GH_FALSO"]; a = sys.argv[1:]
open(d + "/log", "a").write(json.dumps(a) + "\\n")
pr = json.load(open(d + "/pr.json"))
if a[:2] == ["pr", "list"]: print(json.dumps([pr]))
elif a[:2] == ["pr", "view"]: print(json.dumps(pr))
elif a[:2] == ["pr", "comment"]: print("https://exemplo/comentario")
elif a[0] == "api":
    est = [x for x in a if x.startswith("state=")][0][6:].upper()
    pr["statusCheckRollup"].append({"context": "esquadrao/veredito", "state": est})
    json.dump(pr, open(d + "/pr.json", "w"))
'''
SKILL = '''---
name: %s
description: "Use when testing the squad harvest flow end to end, with a fake library and a fake remote, so that the lint has a description of a realistic size to look at while the test runs. Gotcha: none at all."
metadata:
  category: "meta"
  summary: "Skill de teste."
---
# %s
'''


class Base(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.t, True)
        b = self.t / "bin"; b.mkdir()
        (b / "gh").write_text(GH); (b / "gh").chmod(0o755)
        self.gh = self.t / "gh"; self.gh.mkdir()
        self.env = {**os.environ, "PATH": f"{b}:{os.environ['PATH']}", "GH_FALSO": str(self.gh),
                    "GIT_CONFIG_GLOBAL": str(self.t / "gitconfig"), "HOME": str(self.t)}
        (self.t / "gitconfig").write_text("[user]\nname=T\nemail=t@t\n[protocol \"file\"]\nallow=always\n[init]\ndefaultBranch=main\n")
        # agents-skills de mentira, com remoto bare
        s = self.t / "sk"; (s / ".agents/skills/exemplo").mkdir(parents=True)
        (s / ".agents/skills/exemplo/SKILL.md").write_text(SKILL % ("exemplo", "exemplo"))
        ref = s / ".agents/skills/self-managed-project/references"; ref.mkdir(parents=True)
        (ref.parent / "SKILL.md").write_text("canonica")
        for n in ("AGENTS", "CLAUDE", "NEXT_UP"):
            (ref / f"{n}.template.md").write_text(f"# {n} <project-name>\n")
        (ref / "gitignore.template").write_text("tmp/\n/.agents\n/.claude/skills\n.env\n")
        self.git("init", cwd=s); self.git("add", "-A", cwd=s); self.git("commit", "-m", "i", cwd=s)
        self.git("clone", "--bare", s, self.t / "skills.git", cwd=self.t)
        self.p = self.t / "projeto"
        self.sh(REPO / "bin/esquadrao", "init", self.p, "--skills-url", self.t / "skills.git", cwd=self.t)
        self.git("init", "--bare", self.t / "origem.git", cwd=self.t)
        self.git("remote", "add", "origin", self.t / "origem.git")
        self.git("add", "-A"); self.git("commit", "-m", "bootstrap"); self.git("push", "-u", "origin", "main")

    def sh(self, *c, cwd=None, entrada="", falha=False):
        r = subprocess.run([str(x) for x in c], cwd=cwd or self.p, env=self.env, input=entrada, capture_output=True, text=True)
        self.assertEqual(r.returncode != 0, falha, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def git(self, *c, **k): return self.sh("git", *c, **k)
    def e(self, *c, **k): return self.sh(sys.executable, self.p / ".esquadrao/bin/esquadrao", *c, **k)

    def cfg(self, a, b):
        f = self.p / ".esquadrao/config.toml"; t = f.read_text(); self.assertEqual(t.count(a), 1, a); f.write_text(t.replace(a, b))

    def pr(self, **k):
        d = {"number": 7, "title": "x", "headRefName": "m-001-login", "headRefOid": "a" * 40, "isDraft": False,
             "mergeable": "MERGEABLE", "state": "OPEN", "baseRefName": "main", "statusCheckRollup": [], **k}
        (self.gh / "pr.json").write_text(json.dumps(d))

    def missao(self):
        rel = self.e("missao", "nova", "Login", "--agente", "blanka").strip()
        f = self.p / rel
        import re
        f.write_text(re.sub(r"<[^>]*>", "ok", f.read_text()))

    def acao(self): return json.loads(self.e("fila", "--json"))[0]["acao"]


class Instalacao(Base):
    def test_adaptadores(self):
        import re
        self.assertEqual(len(list((self.p / ".claude/agents").glob("*.md"))), 9)
        self.assertEqual(len(list((self.p / ".codex/agents").glob("*.toml"))), 8)
        x = tomllib.loads((self.p / ".codex/agents/xandao.toml").read_text())
        self.assertIn("Agente 2 - Xandão", x["developer_instructions"])
        self.assertNotRegex(x["developer_instructions"], r"\{\{[A-Z]+\}\}")
        tomllib.loads((self.p / ".codex/config.toml").read_text())
        c = (self.p / ".claude/agents/xandao.md").read_text()
        self.assertIn("disallowedTools: Edit, Write, NotebookEdit, Agent", c)
        s = json.loads((self.p / ".claude/settings.json").read_text())
        self.assertEqual(s["agent"], "rene-descartes")
        self.assertIn("projeto", (self.p / "AGENTS.md").read_text())
        self.assertNotIn(".worktrees", self.git("status", "--short"))

    def test_atualizar_preserva(self):
        self.cfg('canal = ""', 'canal = "slack"')
        f = self.p / ".claude/settings.json"; s = json.loads(f.read_text())
        s["hooks"]["Stop"].insert(0, {"hooks": [{"type": "command", "command": "meu"}]}); f.write_text(json.dumps(s))
        a = self.p / "AGENTS.md"; a.write_text("REGRA MINHA\n" + a.read_text())
        self.sh(REPO / "bin/esquadrao", "init", self.p, cwd=self.t)
        self.assertIn('canal = "slack"', (self.p / ".esquadrao/config.toml").read_text())
        self.assertEqual(len(json.loads(f.read_text())["hooks"]["Stop"]), 2)
        self.assertIn("REGRA MINHA", a.read_text()); self.assertEqual(a.read_text().count("ESQUADRAO:START"), 1)
        self.e("sync", "--check")

    def test_sync_remove_agente_que_saiu(self):
        d = self.p / ".claude/agents"
        (d / "antigo.md").write_text((d / "blanka.md").read_text()); (d / "meu.md").write_text("agente do usuario")
        self.assertIn("antigo.md", self.e("sync", "--check", falha=True))
        self.e("sync")
        self.assertFalse((d / "antigo.md").exists()); self.assertTrue((d / "meu.md").exists())

    def test_doctor_cobra_perguntas(self):
        o = self.e("doctor", falha=True)
        self.assertIn("canal: ainda não perguntado", o)
        self.cfg('canal = "" ', 'canal = "slack" '); self.cfg('ferramenta = "" ', 'ferramenta = "nenhum" ')
        o = self.e("doctor", falha=True)
        self.assertIn("[comunicacao] destino", o); self.assertNotIn("[board]", o)

    def test_assinatura(self):
        o = self.e("assinar", "rene-descartes", "Olá")
        self.assertTrue(o.startswith("**Agente 1 - Agente de Planejamento René Descartes**"))
        self.assertTrue(o.strip().endswith("Penso, logo existo"))
        self.cfg('identidade = "personas"', 'identidade = "neutro"')
        self.assertIn("Agente 2 - Agente Revisor", self.e("assinar", "2", "x"))

    def test_clone_novo(self):
        c = self.t / "clone"
        self.git("clone", self.t / "origem.git", c, cwd=self.t)
        self.sh(sys.executable, ".esquadrao/bin/esquadrao", "preparar-clone", cwd=c)
        self.assertTrue((c / ".claude/skills/exemplo/SKILL.md").exists())


class Spawn(Base):
    def test_instala_e_abre(self):
        b = self.t / "bin"
        for h in ("claude", "codex", "opencode"):
            (b / h).write_text('#!/bin/sh\necho "$(basename $0) em $(pwd): $@"\n'); (b / h).chmod(0o755)
        self.sh(sys.executable, REPO / "spawn", "--instalar", cwd=self.t)
        cmd = self.t / ".local/bin/spawn"; url = ("--skills-url", self.t / "skills.git")
        o = self.sh(cmd, "novo app", *url, cwd=self.t)
        self.assertIn(f"claude em {(self.t / 'novo app').resolve()}: Leia o AGENTS.md e inicie", o)
        self.assertIn("codex em", o := self.sh(cmd, ".", "--com", "codex", cwd=self.t / "novo app"))
        self.assertIn("retome", o)
        self.assertIn("--agent rene-descartes", self.sh(cmd, "novo app", "--com", "opencode", cwd=self.t))
        self.assertNotIn("abrindo", self.sh(cmd, "novo app", "--com", "nenhuma", cwd=self.t))
        self.sh(sys.executable, REPO / "spawn", cwd=self.t, falha=True)

    def test_de_dentro_do_setup_nasce_ao_lado(self):
        c = self.t / "setup"
        shutil.copytree(REPO, c, ignore=shutil.ignore_patterns(".git"))
        self.sh(sys.executable, "spawn", "app", "--com", "nenhuma", "--skills-url", self.t / "skills.git", cwd=c)
        self.assertTrue((self.t / "app/.esquadrao").is_dir()); self.assertFalse((c / "app").exists())


class Fluxo(Base):
    def test_decisao_da_fila(self):
        ok = {"name": "t", "status": "COMPLETED", "conclusion": "SUCCESS", "startedAt": "2"}
        ruim = {**ok, "conclusion": "FAILURE", "startedAt": "1"}
        v = lambda s: {"context": "esquadrao/veredito", "state": s}
        for k, esperado in [
            ({}, "REVISAR"), ({"isDraft": True}, "AGUARDAR"), ({"mergeable": "CONFLICTING"}, "CONFLITO"),
            ({"statusCheckRollup": [ruim]}, "CI_FALHOU"), ({"statusCheckRollup": [ruim, ok]}, "REVISAR"),
            ({"statusCheckRollup": [{**ok, "status": "IN_PROGRESS"}]}, "AGUARDAR"),
            ({"statusCheckRollup": [ok, v("FAILURE")]}, "CORRIGIR"), ({"statusCheckRollup": [ok, v("SUCCESS")]}, "MERGE"),
            ({"statusCheckRollup": [v("SUCCESS")], "mergeable": "UNKNOWN"}, "AGUARDAR")]:
            self.pr(**k); self.assertEqual(self.acao(), esperado, k)
        self.cfg("tem_ci = false", "tem_ci = true"); self.pr(); self.assertEqual(self.acao(), "AGUARDAR")

    def test_missao_ate_colheita(self):
        self.missao()
        o = self.e("worktree", "criar", "M-001"); w = self.p / ".worktrees/m-001"
        self.assertTrue((w / ".agents/skills/exemplo/SKILL.md").exists(), o)
        # registrado de dentro da worktree, cai no checkout principal
        o = self.sh(sys.executable, ".esquadrao/bin/esquadrao", "aprendi", "--agente", "blanka", "--missao", "m-001",
                    "lib X | default Y | passar Z", cwd=w)
        ident = o.strip()
        self.assertIn(ident, self.e("colheita", "status")); self.assertIn("exemplo: Use when", self.e("colheita", "catalogo"))
        self.assertEqual(self.git("status", "--porcelain", cwd=w), "")
        self.assertIn("em_andamento", self.e("worktree", "remover", "M-001", falha=True))

        self.pr(); arq = self.t / "v.md"
        arq.write_text((REPO / "nucleo/modelos/veredito-reprovado.md").read_text())
        self.assertIn("preencher", self.e("veredito", "7", "reprovado", "--sha", "a" * 40, "--arquivo", arq, falha=True))
        arq.write_text("## Critérios de aceite\n- [x] entra\n## Evidências\npytest: 3 passed\n## Encaminhamento\nmerge\n")
        self.assertIn("mudou", self.e("veredito", "7", "aprovado", "--sha", "b" * 40, "--arquivo", arq, falha=True))
        self.assertIn("REVISAR", self.e("merge", "7", falha=True))
        self.e("veredito", "7", "aprovado", "--sha", "a" * 40, "--arquivo", arq)
        self.cfg("exige_ok_humano = false", "exige_ok_humano = true"); self.assertIn("ok humano", self.e("merge", "7", falha=True))
        self.cfg("exige_ok_humano = true", "exige_ok_humano = false"); self.e("merge", "7")
        self.assertIn("--match-head-commit", (self.gh / "log").read_text())
        self.e("worktree", "remover", "M-001"); self.assertFalse(w.exists())

        # trava: hook e push
        self.assertEqual(json.loads(self.e("hook-stop", entrada="{}"))["decision"], "block")
        self.assertEqual(self.e("hook-stop", entrada='{"stop_hook_active": true}'), "")
        self.git("commit", "-am", "estado"); self.assertIn("recusado", self.git("push", "origin", "main", falha=True))
        self.assertIn(ident, self.e("colheita", "fechar", "M-001", "--linha", "Harvest: nothing", falha=True))

        # colheita
        self.cfg("termos_proibidos = []", 'termos_proibidos = ["ClienteX"]')
        self.e("colheita", "preparar"); sk = self.p / ".agents-skills/.agents/skills"
        f = sk / "exemplo/SKILL.md"; base = f.read_text()
        f.write_text(base + "\nNo clientex o default é Y\n")
        self.assertIn("termo proibido", self.e("colheita", "publicar", "-m", "docs: exemplo", falha=True))
        f.write_text(base + "\nO default é Y; passe Z\n")
        self.assertIn("não publicada", self.e("colheita", "resolver", ident, "--skill", "exemplo", falha=True))
        (sk / "self-managed-project/SKILL.md").write_text("mexi")
        self.assertIn("canônica", self.e("colheita", "publicar", "-m", "x", falha=True))
        self.git("checkout", "HEAD", "--", ".agents/skills/self-managed-project", cwd=self.p / ".agents-skills")
        self.e("colheita", "publicar", "-m", "docs: exemplo")
        self.assertIn("docs: exemplo", self.git("log", "--oneline", "main", cwd=self.t / "skills.git"))
        self.e("colheita", "resolver", ident, "--skill", "exemplo")
        self.e("colheita", "fechar", "M-001", "--linha", "Harvest: exemplo (update)")
        self.assertEqual(self.e("hook-stop", entrada="{}"), "")
        self.git("add", "-A"); self.git("commit", "-m", "colheita"); self.git("push", "origin", "main")

    def test_cobra_sem_missao(self):
        self.cfg("limite_commits = 15", "limite_commits = 3")
        self.git("commit", "-am", "c")
        self.e("colheita", "fechar", "--linha", "Harvest: nothing — bootstrap")
        self.assertEqual(self.e("hook-stop", entrada="{}"), "")
        for i in range(3): self.git("commit", "--allow-empty", "-m", str(i))
        self.assertIn("3 commits", self.e("hook-stop", entrada="{}"))

    def test_segredo_barrado(self):
        self.assertIn("segredo", self.e("aprendi", "--agente", "blanka", "use token=abcd1234efgh", falha=True))
        self.assertEqual(self.e("hook-stop", entrada="lixo"), "")

    def test_aprendi_em_paralelo(self):
        c = [sys.executable, str(self.p / ".esquadrao/bin/esquadrao"), "aprendi", "--agente", "blanka", "x"]
        ps = [subprocess.Popen(c, cwd=self.p, env=self.env, stdout=subprocess.PIPE) for _ in range(12)]
        ids = {p.communicate()[0] for p in ps}
        self.assertEqual(len(ids), 12)
        self.assertEqual((self.p / ".esquadrao/aprendizados.md").read_text().count("- [ ]"), 12)

    def test_veredito_documento(self):
        arq = self.t / "v.md"; arq.write_text((REPO / "nucleo/modelos/veredito-reprovado.md").read_text().replace("<", "").replace(">", ""))
        self.assertIn("reprovado.md", self.e("veredito", "reprovado", "--doc", "AGENTS.md", "--arquivo", arq))


if __name__ == "__main__":
    unittest.main()
