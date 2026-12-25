#!/usr/bin/env python3
"""Run format and linker regression tests in temporary directories only."""

import importlib.util
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

# Do not write __pycache__ into the source bundle when loading the checker.
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("check_static", ROOT / "bin/check-static.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


def global_skills():
    return [path for path in (ROOT / "global/skills").iterdir() if path.is_dir()]


def destinations(host, include_global=True):
    """Map each linked path to its source. Only the linker uses global skills."""
    result = {}
    shared = global_skills() if include_global else []
    if host in ("all", "claude"):
        for path in (ROOT / "template/.claude/agents").glob("*.md"):
            result[Path(".claude/agents") / path.name] = path
        for path in [*(ROOT / "template/.claude/skills").iterdir(), *shared]:
            if path.is_dir():
                result[Path(".claude/skills") / path.name] = path
    if host in ("all", "codex"):
        for path in (ROOT / "template/.codex/agents").glob("*.toml"):
            result[Path(".codex/agents") / path.name] = path
        for path in [*(ROOT / "template/.agents/skills").iterdir(), *shared]:
            if path.is_dir():
                result[Path(".agents/skills") / path.name] = path
    return result


class LinkerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="agent-setup-test-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def run_linker(self, destination, host="all", prune=False, repository=ROOT):
        # Leave HOME unchanged. The linker has a dedicated test destination.
        env = os.environ.copy()
        env["AGENT_SETUP_HOME"] = str(destination)
        args = ["bash", str(repository / "bin/link-global.sh"), "--host", host]
        if prune:
            args.append("--prune")
        result = subprocess.run(args, env=env, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return result

    def test_both_hosts_selection_and_idempotence(self):
        for host in ("all", "claude", "codex"):
            with self.subTest(host=host):
                destination = self.base / host
                expected = destinations(host)
                self.run_linker(destination, host)
                for relative, source in expected.items():
                    link = destination / relative
                    self.assertTrue(link.is_symlink(), str(link))
                    self.assertEqual(link.resolve(), source.resolve())
                self.run_linker(destination, host)
                actual = {path.relative_to(destination): path.resolve()
                          for path in destination.rglob("*") if path.is_symlink()}
                self.assertEqual(actual, {path: source.resolve() for path, source in expected.items()})
                if host == "claude":
                    self.assertFalse((destination / ".codex").exists())
                    self.assertFalse((destination / ".agents").exists())
                if host == "codex":
                    self.assertFalse((destination / ".claude").exists())

    def test_global_skills_link_to_one_source_for_both_hosts(self):
        destination = self.base / "global"
        self.run_linker(destination)
        skills = global_skills()
        self.assertIn("plan-together", [path.name for path in skills])
        for source in skills:
            for directory in (".claude/skills", ".agents/skills"):
                link = destination / directory / source.name
                self.assertTrue(link.is_symlink(), str(link))
                self.assertEqual(link.resolve(), source.resolve())

    def test_real_files_directories_and_settings_survive(self):
        destination = self.base / "existing"
        for relative, source in destinations("all").items():
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                target.mkdir()
                (target / "owner-file").write_text("keep directory\n")
            else:
                target.write_text("keep file\n")
        settings = [destination / ".claude/settings.json", destination / ".codex/config.toml"]
        for path in settings:
            path.write_text("keep settings\n")
        self.run_linker(destination, prune=True)
        for relative, source in destinations("all").items():
            target = destination / relative
            self.assertFalse(target.is_symlink())
            preserved = target / "owner-file" if source.is_dir() else target
            self.assertEqual(preserved.read_text(), "keep directory\n" if source.is_dir() else "keep file\n")
        for path in settings:
            self.assertEqual(path.read_text(), "keep settings\n")

    def test_existing_symlinks_can_be_replaced(self):
        destination = self.base / "old-links"
        for relative in destinations("all"):
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(self.base / "old-missing-source")
        self.run_linker(destination)
        for relative, source in destinations("all").items():
            self.assertEqual((destination / relative).resolve(), source.resolve())

    def test_prune_removes_only_dead_repository_links(self):
        destination = self.base / "prune"
        self.run_linker(destination)
        directories = {relative.parent for relative in destinations("all")}
        preserved = []
        removed = []
        for relative in directories:
            directory = destination / relative
            dead_owned = directory / "removed-owned"
            dead_owned.symlink_to(ROOT / "template/removed-entry-for-test")
            removed.append(dead_owned)
            for name, target in (
                ("unrelated-dead", self.base / "foreign/missing"),
                ("similar-prefix-dead", Path(str(ROOT) + "-other") / "missing"),
                ("relative-dead", Path("../unrelated-missing")),
                ("live-owned", ROOT / "README.md"),
                ("escaped-dead", ROOT / ".." / "unrelated-missing"),
            ):
                link = directory / name
                link.symlink_to(target)
                preserved.append((link, os.readlink(link)))
            real = directory / "real-file"
            real.write_text("keep real\n")
            preserved.append((real, None))
        self.run_linker(destination, prune=True)
        for link in removed:
            self.assertFalse(link.is_symlink(), str(link))
        for path, target in preserved:
            if target is None:
                self.assertEqual(path.read_text(), "keep real\n")
            else:
                self.assertTrue(path.is_symlink(), str(path))
                self.assertEqual(os.readlink(path), target)

    def test_prune_respects_selected_host(self):
        destination = self.base / "host-prune"
        self.run_linker(destination)
        claude = destination / ".claude/agents/dead-owned"
        codex = destination / ".codex/agents/dead-owned"
        for link in (claude, codex):
            link.symlink_to(ROOT / "template/removed-entry-for-test")
        self.run_linker(destination, "claude", prune=True)
        self.assertFalse(claude.is_symlink())
        self.assertTrue(codex.is_symlink())
        self.run_linker(destination, "codex", prune=True)
        self.assertFalse(codex.is_symlink())

    def test_prune_preserves_escape_through_symlinked_parent(self):
        repository = self.base / "fixture-repo"
        (repository / "bin").mkdir(parents=True)
        shutil.copyfile(ROOT / "bin/link-global.sh", repository / "bin/link-global.sh")
        foreign = self.base / "foreign"
        foreign.mkdir()
        (repository / "escape").symlink_to(foreign, target_is_directory=True)
        destination = self.base / "parent-escape"
        directory = destination / ".claude/agents"
        directory.mkdir(parents=True)
        escaped = directory / "foreign-dead"
        escaped.symlink_to(repository / "escape/missing")
        unknown = directory / "unresolvable-parent"
        unknown.symlink_to(repository / "absent-parent/missing")
        self.run_linker(destination, "claude", prune=True, repository=repository)
        self.assertTrue(escaped.is_symlink())
        self.assertTrue(unknown.is_symlink())


def source_files(host):
    """Map each copied file path in a project to its source file."""
    result = {}
    for relative, source in destinations(host, include_global=False).items():
        if source.is_dir():
            for path in source.rglob("*"):
                if path.is_file() and not path.name.startswith("."):
                    result[relative / path.relative_to(source)] = path
        else:
            result[relative] = source
    return result


class CopierTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="agent-setup-copy-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def project(self, name="project"):
        project = self.base / name
        project.mkdir()
        (project / "README.md").write_text("project\n")
        return project

    def run_copier(self, *args, answer=None, cwd=None, expect=0):
        command = ["bash", str(ROOT / "bin/copy-project.sh"), *map(str, args)]
        result = subprocess.run(command, input=answer, cwd=cwd, capture_output=True,
                                text=True, timeout=20)
        self.assertEqual(result.returncode, expect, result.stderr + result.stdout)
        return result

    def files(self, project):
        return {path.relative_to(project) for path in project.rglob("*") if path.is_file()}

    def test_both_hosts_selection_and_idempotence(self):
        for host in ("all", "claude", "codex"):
            with self.subTest(host=host):
                project = self.project(host)
                expected = source_files(host)
                self.run_copier("--host", host, "--yes", project)
                self.assertEqual(self.files(project), set(expected) | {Path("README.md")})
                for relative, source in expected.items():
                    path = project / relative
                    self.assertFalse(path.is_symlink(), str(path))
                    self.assertEqual(path.read_bytes(), source.read_bytes())
                second = self.run_copier("--host", host, project)
                self.assertIn(f"Nothing to copy: {len(expected)} files are up to date", second.stdout)

    def test_global_skills_are_never_copied(self):
        project = self.project()
        result = self.run_copier("--yes", project)
        for source in global_skills():
            self.assertNotIn(source.name, result.stdout)
            self.assertEqual(list(project.rglob(source.name)), [])

    def test_confirmation_lists_files_and_controls_the_copy(self):
        project = self.project()
        role = project / ".claude/agents/consultant.md"
        role.parent.mkdir(parents=True)
        role.write_text("local role\n")
        own_role = project / ".claude/agents/project-own.md"
        own_role.write_text("keep role\n")
        for answer in ("n\n", "", "maybe\n"):
            with self.subTest(answer=answer):
                result = self.run_copier(project, answer=answer, expect=1)
                self.assertIn("overwrite: .claude/agents/consultant.md", result.stdout)
                self.assertIn("new:       .codex/agents/lead-dev.toml", result.stdout)
                self.assertIn("Cancelled", result.stdout)
                self.assertEqual(self.files(project), {Path("README.md"), role.relative_to(project),
                                                       own_role.relative_to(project)})
                self.assertEqual(role.read_text(), "local role\n")
        result = self.run_copier(project, answer="y\n")
        self.assertIn(f"Done: {len(source_files('all'))} files copied", result.stdout)
        self.assertEqual(role.read_bytes(), (ROOT / "template/.claude/agents/consultant.md").read_bytes())
        self.assertEqual(own_role.read_text(), "keep role\n")

    def test_only_changed_files_are_listed(self):
        project = self.project()
        self.run_copier("--yes", project)
        role = project / ".codex/agents/lead-dev.toml"
        role.write_text("old version\n")
        extra = project / ".claude/skills/implement/notes.md"
        extra.write_text("keep skill file\n")
        result = self.run_copier("--yes", project)
        listed = [line for line in result.stdout.splitlines() if line.startswith(("new:", "overwrite:"))]
        self.assertEqual(listed, ["overwrite: .codex/agents/lead-dev.toml"])
        self.assertEqual(role.read_bytes(), (ROOT / "template/.codex/agents/lead-dev.toml").read_bytes())
        self.assertEqual(extra.read_text(), "keep skill file\n")

    def test_default_target_is_current_directory(self):
        project = self.project()
        self.run_copier("--yes", cwd=project)
        self.assertEqual(self.files(project), set(source_files("all")) | {Path("README.md")})

    def test_symlinks_are_replaced_without_writing_through(self):
        project = self.project()
        outside_file = self.base / "outside.md"
        outside_file.write_text("outside\n")
        outside_skill = self.base / "outside-skill"
        outside_skill.mkdir()
        (outside_skill / "SKILL.md").write_text("outside skill\n")
        role = project / ".claude/agents/consultant.md"
        skill = project / ".agents/skills/codereview"
        skill_file = project / ".claude/skills/implement/SKILL.md"
        for path in (role, skill, skill_file):
            path.parent.mkdir(parents=True, exist_ok=True)
        role.symlink_to(outside_file)
        skill.symlink_to(outside_skill, target_is_directory=True)
        skill_file.symlink_to(outside_file)
        self.run_copier("--yes", project)
        for path in (role, skill, skill_file):
            self.assertFalse(path.is_symlink(), str(path))
        self.assertEqual(role.read_bytes(), (ROOT / "template/.claude/agents/consultant.md").read_bytes())
        self.assertEqual(skill_file.read_bytes(), (ROOT / "template/.claude/skills/implement/SKILL.md").read_bytes())
        self.assertEqual(outside_file.read_text(), "outside\n")
        self.assertEqual([path.name for path in outside_skill.iterdir()], ["SKILL.md"])
        self.assertEqual((outside_skill / "SKILL.md").read_text(), "outside skill\n")

    def test_invalid_arguments_fail(self):
        project = self.project()
        for args in ((self.base / "missing",), (ROOT,), ("--host", "other", project),
                     (project, project), ("--unknown",)):
            with self.subTest(args=args):
                self.run_copier("--yes", *args, expect=2)
        self.assertEqual(self.files(project), {Path("README.md")})


class FormatTests(unittest.TestCase):
    def test_repository_fixtures_reject_invalid_artifacts(self):
        with tempfile.TemporaryDirectory(prefix="agent-setup-format-") as temporary:
            root = Path(temporary)
            for directory in ("template", "global", "stacks", "bin"):
                shutil.copytree(ROOT / directory, root / directory)
            for filename in ("README.md", "AGENTS.md", "CLAUDE.md"):
                shutil.copyfile(ROOT / filename, root / filename)
            CHECK.validate(root)
            mutations = (
                ("template/.codex/agents/consultant.toml", lambda text: text + '\nname = "duplicate"\n', "Cannot overwrite"),
                ("template/.claude/settings.json", lambda text: text + "{", "Extra data"),
                ("template/.agents/skills/implement/SKILL.md", lambda text: text.replace("name: implement", "name: wrong", 1), "name mismatch"),
                ("global/skills/plan-together/SKILL.md", lambda text: text.replace("name: plan-together", "name: wrong", 1), "name mismatch"),
                ("global/skills/plan-together/SKILL.md", lambda text: text.replace("\n---\n", "\ncontext: fork\n---\n", 1), "unknown metadata fields"),
                ("stacks/STACK-TEMPLATE.md", lambda text: text.replace("`$TEST_CMD`", "`$MISSING_CMD`"), "TEST_CMD"),
                ("stacks/STACK-TS.md", lambda text: text.replace("## 15. ", "## ", 1), "sections 0-15"),
                ("stacks/STACK-RUST.md", lambda text: text.replace("`$CLEAN_CMD`", "`$TIDY_CMD`", 1), "CLEAN_CMD"),
                ("template/AGENTS.md", lambda text: text.replace("## Clean-up", "## Tidy", 1), "missing Clean-up section"),
                ("template/CLAUDE.md", lambda text: text.replace("## Stacked PRs", "## Branches"), "expected one Stacked PRs"),
                ("template/.agents/skills/implement/SKILL.md", lambda text: text.replace("preceding layer", "first layer"), "Stacked PRs sections differ"),
                ("template/.claude/skills/project-manager/SKILL.md", lambda text: text.replace("in parallel", "in sequence"), "Stack reviews sections differ"),
                ("template/.agents/skills/project-manager/SKILL.md", lambda text: text.replace("Retarget the next PR", "Skip the next PR"), "Merge and release sections differ"),
                ("template/CLAUDE.md", lambda text: text.replace("git worktree remove", "git worktree drop", 1), "must name git worktree remove"),
                ("template/.agents/skills/codereview/SKILL.md", lambda text: text.replace("`$CLEAN_CMD`", "the clean command"), r"missing \$CLEAN_CMD"),
                ("template/.claude/agents/lead-dev.md", lambda text: text.replace("model: claude-opus-5-6", "model: opus", 1), "model must be claude-opus-5-6"),
                ("template/.claude/agents/consultant.md", lambda text: text.replace("effort: high\n", "", 1), "effort must be high"),
                ("template/.claude/agents/qa-enforcer.md", lambda text: text.replace("model: inherit", "model: inherit\neffort: high", 1), "unexpected effort"),
                ("template/.codex/agents/qa-enforcer.toml", lambda text: text.replace('model = "gpt-6.3-astra"', 'model = "gpt-6.3"', 1), "model must be gpt-6.3-astra"),
                ("template/.codex/agents/lead-dev.toml", lambda text: text.replace("\ndeveloper_instructions", '\nmodel = "gpt-6.3-astra"\ndeveloper_instructions', 1), "unexpected model pin"),
                ("template/.claude/skills/project-manager/SKILL.md", lambda text: text.replace("`effort: high` |", "`effort: max` |", 1), "routing blocks differ"),
                ("template/.agents/skills/project-manager/SKILL.md", lambda text: text.replace("<!-- routing:end -->", "", 1), "expected one routing block"),
                ("template/DOCTRINE.md", lambda text: text + "\nUse claude-opus-5-6.\n", "belongs in the routing block"),
                ("README.md", lambda text: text.replace("`gpt-6.3-astra`", "`gpt-6.1-terra`", 1), "differs from the constants"),
                ("README.md", lambda text: re.sub(r"\| `STACK-TS\.md` +\|", "| `STACK-NONE.md` |", text, count=1), "profile table mismatch"),
            )
            for relative, change, error in mutations:
                with self.subTest(relative=relative):
                    path = root / relative
                    original = path.read_text()
                    try:
                        path.write_text(change(original))
                        with self.assertRaisesRegex(ValueError, error):
                            CHECK.validate(root)
                    finally:
                        path.write_text(original)
            extra_entries = (
                ("template/.claude/agents/unexpected.md", False, "role set mismatch"),
                ("template/.codex/agents/unexpected.toml", False, "role set mismatch"),
                ("template/.claude/skills/unexpected", True, "skill set mismatch"),
                ("template/.agents/skills/unexpected", True, "skill set mismatch"),
                ("global/skills/unexpected", True, "skill set mismatch"),
                ("template/.claude/agents/unexpected.md", True, "role set mismatch"),
                ("template/.codex/agents/unexpected.toml", True, "role set mismatch"),
                ("stacks/stack-unexpected.md", False, "profile names must match"),
                ("stacks/STACK-UNEXPECTED", True, "profile names must match"),
            )
            for relative, directory, error in extra_entries:
                with self.subTest(extra=relative, directory=directory):
                    path = root / relative
                    try:
                        if directory:
                            path.mkdir()
                        else:
                            path.write_text("Unexpected role fixture.\n")
                        with self.assertRaisesRegex(ValueError, error):
                            CHECK.validate(root)
                    finally:
                        if directory:
                            path.rmdir()
                        else:
                            path.unlink()
            CHECK.validate(root)
            original = CHECK.GLOBAL_SKILLS
            try:
                CHECK.GLOBAL_SKILLS = ("implement",)
                with self.assertRaisesRegex(ValueError, "collide with template skills"):
                    CHECK.validate(root)
            finally:
                CHECK.GLOBAL_SKILLS = original
            for relative in ("template/DOCTRINE.md", "global/skills/plan-together/SKILL.md"):
                with self.subTest(missing=relative):
                    path = root / relative
                    original = path.read_text()
                    try:
                        path.unlink()
                        with self.assertRaisesRegex(ValueError, f"missing file: {relative}"):
                            CHECK.validate(root)
                    finally:
                        path.write_text(original)

    def test_frontmatter_accepts_emitted_scalars(self):
        value = CHECK.frontmatter('---\nname: sample\ndescription: >\n  Line one.\n  Line two.\nuser-invocable: true\n---\nBody.', "fixture")
        self.assertEqual(value["description"], "Line one. Line two.")
        self.assertIs(value["user-invocable"], True)

    def test_frontmatter_rejects_ambiguous_or_incomplete_input(self):
        invalid = (
            "name: sample\n---\nBody.",
            "---\nname: sample\n",
            "---\nname: sample\nname: duplicate\n---\nBody.",
            "---\nname: [sample]\n---\nBody.",
            "---\nname: value: ambiguous\n---\nBody.",
            '---\nname: "unterminated\n---\nBody.',
            "---\nname: sample\n---\n",
        )
        for text in invalid:
            with self.subTest(text=text), self.assertRaises(ValueError):
                CHECK.frontmatter(text, "fixture")

    def test_settings_rejects_bad_json_and_shape(self):
        invalid = ('{', '{"permissions":{},"permissions":{}}',
                   '{"permissions":{"allow":"*","deny":[]}}')
        for text in invalid:
            with self.subTest(text=text), self.assertRaises(ValueError):
                CHECK.settings(text)

    def test_invalid_hook_script_fails_without_execution(self):
        data = {"permissions": {"allow": [], "deny": []}, "hooks": {
            "PreToolUse": [{"matcher": "Bash", "hooks": [{
                "type": "command", "command": "bash -c 'if then'"}]}]}}
        with self.assertRaises(ValueError):
            CHECK.settings(json.dumps(data))


if __name__ == "__main__":
    unittest.main(verbosity=2)
