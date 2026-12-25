#!/usr/bin/env python3
"""Check the emitted static formats, not agent behavior or vendor schemas.

Stack profiles must use the STACK-<NAME>.md file name, contain sections 0-15
in order, and define the six command rows. The README profile table must
list exactly the profiles in stacks/.

Role files pin the models in the constants below. Both project-manager skills
hold the same routing block. Copied contracts hold no model id.

Both host contracts hold a Clean-up section, and each build or review skill
names $CLEAN_CMD.

Shared user-only skills in global/skills/ serve both hosts. Their names must
not collide with the template skills, and their metadata must stay
host-neutral.

Frontmatter uses a small YAML subset: flat string/boolean fields, quoted
strings, and indented folded/literal strings. Reject unsupported syntax.
"""

import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

if sys.version_info < (3, 11):
    sys.exit("check failed: Python 3.11 or newer is required")
import tomllib


ROOT = Path(__file__).resolve().parent.parent
ROLES = ("consultant", "lead-dev", "qa-enforcer")
SKILLS = ("project-manager", "implement", "codereview")
GLOBAL_SKILLS = ("plan-together",)
COMMANDS = ("FORMAT_CMD", "LINT_CMD", "BUILD_CMD", "TEST_CMD", "VERIFY_CMD", "CLEAN_CMD")
# Each file that tells an agent to build or review must also tell it to
# clean up, so worktrees and build outputs do not fill the disk.
CLEANUP_CONTRACTS = ("template/CLAUDE.md", "template/AGENTS.md")
CLEANUP_FILES = (*CLEANUP_CONTRACTS,
                 *(f"template/{host}/skills/{skill}/SKILL.md"
                   for host in (".claude", ".agents") for skill in ("implement", "project-manager")),
                 "template/.agents/skills/codereview/SKILL.md")
# Model routing. The implementation and consulting roles run on the
# build model. Code review runs on the review model. A model change edits
# these constants; the check then names each file that still differs.
BUILD_MODEL = "claude-opus-5-6"
REVIEW_MODEL = "gpt-6.3-astra"
EFFORT = "high"
BUILD_ROLES = ("consultant", "lead-dev")
READ_ONLY_ROLES = ("consultant",)
REVIEW_ROLE = "qa-enforcer"
MODEL_ID = re.compile(r"\bclaude-[a-z]+-\d+(?:-\d+)?\b|\bgpt-\d+(?:\.\d+)?(?:-[a-z]+)?\b")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(root, relative):
    path = root / relative
    require(path.is_file(), f"missing file: {relative}")
    return path.read_text(encoding="utf-8")


def string(value, context):
    require(isinstance(value, str) and bool(value.strip()), f"{context}: expected a nonempty string")


def scalar(value, context):
    if value in ("true", "false"):
        return value == "true"
    if value.startswith('"'):
        parsed = json.loads(value)
        string(parsed, context)
        return parsed
    if value.startswith("'"):
        require(re.fullmatch(r"'(?:[^']|'')*'", value), f"{context}: invalid quoted scalar")
        return value[1:-1].replace("''", "'")
    require(value and not value.startswith(tuple("[{&*!|>@`")), f"{context}: unsupported YAML scalar")
    require(not re.search(r":(?:\s|$)|\s#", value), f"{context}: quote YAML punctuation in this scalar")
    require(value.lower() not in ("null", "~", "yes", "no", "on", "off") and
            not re.fullmatch(r"[-+]?\d+(?:\.\d+)?", value), f"{context}: expected a string or boolean")
    return value


def frontmatter(text, context):
    lines = text.splitlines()
    require(lines and lines[0] == "---", f"{context}: missing frontmatter start")
    try:
        end = lines.index("---", 1)
    except ValueError as error:
        raise ValueError(f"{context}: missing frontmatter end") from error
    fields = {}
    index = 1
    while index < end:
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        match = re.fullmatch(r"([a-z][a-z0-9-]*): (.*)", line)
        require(match is not None, f"{context}:{index + 1}: unsupported YAML field")
        key, value = match.groups()
        require(key not in fields, f"{context}: duplicate metadata field {key}")
        index += 1
        if value in (">", "|", ">-", "|-"):
            parts = []
            while index < end and (not lines[index] or lines[index].startswith("  ")):
                parts.append(lines[index][2:])
                index += 1
            value = (" " if value.startswith(">") else "\n").join(parts)
            string(value, f"{context}: {key}")
        else:
            value = scalar(value, f"{context}: {key}")
        fields[key] = value
    require(bool("\n".join(lines[end + 1:]).strip()), f"{context}: missing instruction body")
    return fields


def metadata(text, context, expected_name, allowed):
    fields = frontmatter(text, context)
    require(not (fields.keys() - allowed), f"{context}: unknown metadata fields {fields.keys() - allowed}")
    require(fields.get("name") == expected_name, f"{context}: name mismatch")
    string(fields.get("description"), f"{context}: description")
    for key, value in fields.items():
        if key in ("user-invocable", "disable-model-invocation", "background"):
            require(isinstance(value, bool), f"{context}: {key} must be boolean")
        else:
            string(value, f"{context}: {key}")
    return fields


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON field: {key}")
        result[key] = value
    return result


def shell_syntax(command, context):
    result = subprocess.run(["bash", "-n", "-c", command], capture_output=True, text=True)
    require(result.returncode == 0, f"{context}: {result.stderr.strip()}")
    # The emitted hooks wrap another shell program in `bash -c`. Parse that too.
    words = shlex.split(command)
    if len(words) >= 3 and words[:2] == ["bash", "-c"]:
        result = subprocess.run(["bash", "-n", "-c", words[2]], capture_output=True, text=True)
        require(result.returncode == 0, f"{context}: inner script: {result.stderr.strip()}")


def settings(text):
    data = json.loads(text, object_pairs_hook=unique_object)
    require(isinstance(data, dict), "settings: expected an object")
    for key in ("allow", "deny"):
        values = data.get("permissions", {}).get(key)
        require(isinstance(values, list), f"settings: permissions.{key} must be a list")
        for value in values:
            string(value, f"settings: permissions.{key}")
    environment = data.get("env", {})
    require(isinstance(environment, dict), "settings: env must be an object")
    for key, value in environment.items():
        string(value, f"settings: env.{key}")
    hooks = data.get("hooks", {})
    require(isinstance(hooks, dict), "settings: hooks must be an object")
    for event, groups in hooks.items():
        require(isinstance(groups, list), f"settings: {event} must be a list")
        for group in groups:
            require(isinstance(group, dict), f"settings: {event} hook group must be an object")
            string(group.get("matcher"), f"settings: {event} matcher")
            require(isinstance(group.get("hooks"), list), f"settings: {event} hooks must be a list")
            for hook in group["hooks"]:
                require(isinstance(hook, dict) and hook.get("type") == "command",
                        f"settings: {event}: checker supports command hooks only")
                string(hook.get("command"), f"settings: {event} command")
                shell_syntax(hook["command"], f"settings: {event}")


def routing(root):
    """Check the routing block and keep model ids out of copied contracts."""
    blocks = []
    for host in (".claude", ".agents"):
        relative = f"template/{host}/skills/project-manager/SKILL.md"
        found = re.findall(r"<!-- routing:start -->\n(.*?)\n<!-- routing:end -->", read(root, relative), re.S)
        require(len(found) == 1, f"{relative}: expected one routing block")
        blocks.append(found[0])
    require(blocks[0] == blocks[1], "project-manager skills: routing blocks differ")
    rows = {}
    for line in blocks[0].splitlines()[2:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        require(len(cells) == 5, "routing block: expected five columns")
        for role in re.findall(r"`([a-z-]+)`", cells[1]):
            rows[role] = tuple(cells[2:])
    build = ("`claudeAgent`", f"`{BUILD_MODEL}`", f"`effort: {EFFORT}`")
    review = ("`codex`", f"`{REVIEW_MODEL}`", f"`reasoningEffort: {EFFORT}`")
    expected = {role: build for role in BUILD_ROLES} | {REVIEW_ROLE: review}
    require(rows == expected, "routing block: roles or targets differ from the constants")
    # Copied contracts never update implicitly, so they must hold no model id.
    for relative in ("template/DOCTRINE.md", "template/CLAUDE.md", "template/AGENTS.md",
                     "template/VISION.md", *(str(path.relative_to(root)) for path in
                                             sorted((root / "stacks").glob("*.md")))):
        for found in MODEL_ID.findall(read(root, relative)):
            raise ValueError(f"{relative}: model id {found} belongs in the routing block")
    # A stale literal elsewhere in the template or README is a missed update.
    paths = [root / "README.md", *(path for path in sorted((root / "template").rglob("*"))
                                   if path.is_file() and path.suffix in (".md", ".toml"))]
    for path in paths:
        for found in MODEL_ID.findall(path.read_text(encoding="utf-8")):
            require(found in (BUILD_MODEL, REVIEW_MODEL),
                    f"{path.relative_to(root)}: model id {found} differs from the constants")


def validate(root):
    for relative in ("README.md", "AGENTS.md", "CLAUDE.md", "template/DOCTRINE.md",
                     "template/VISION.md", "template/.github/pull_request_template.md",
                     "stacks/STACK-TEMPLATE.md"):
        require(bool(read(root, relative).strip()), f"empty file: {relative}")
    for host in ("CLAUDE", "AGENTS"):
        text = read(root, f"template/{host}.md")
        require("DOCTRINE.md" in text, f"template/{host}.md: missing shared doctrine reference")

    settings(read(root, "template/.claude/settings.json"))
    for script in (root / "bin").glob("*.sh"):
        result = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        require(result.returncode == 0, f"{script.name}: {result.stderr.strip()}")

    # Match the non-hidden entries that link-global.sh can distribute. A role
    # glob can also select a directory, so do not limit it to regular files.
    for host, suffix in ((".claude", ".md"), (".codex", ".toml")):
        relative = f"template/{host}/agents"
        expected = {role + suffix for role in ROLES}
        actual = {path.name for path in (root / relative).glob(f"*{suffix}")
                  if path.exists() and not path.name.startswith(".")}
        require(actual == expected,
                f"{relative}: role set mismatch; missing={sorted(expected - actual)}, "
                f"unexpected={sorted(actual - expected)}")
    # The linker links template skills and global skills into the same user
    # directories. A shared name would silently replace a template skill link.
    require(not set(SKILLS) & set(GLOBAL_SKILLS), "global skill names collide with template skills")
    for relative, names in (("template/.claude/skills", SKILLS), ("template/.agents/skills", SKILLS),
                            ("global/skills", GLOBAL_SKILLS)):
        expected = set(names)
        actual = {path.name for path in (root / relative).glob("*")
                  if path.is_dir() and not path.name.startswith(".")}
        require(actual == expected,
                f"{relative}: skill set mismatch; missing={sorted(expected - actual)}, "
                f"unexpected={sorted(actual - expected)}")

    for role in ROLES:
        relative = f"template/.claude/agents/{role}.md"
        fields = metadata(read(root, relative), relative, role,
                          {"name", "description", "tools", "disallowed-tools", "model",
                           "effort", "skills", "background", "memory"})
        string(fields.get("tools"), f"{relative}: tools")
        # Claude cannot start the review model. Its reviewer inherits the
        # session model; the Claude codereview skill hands review off.
        if role in BUILD_ROLES:
            require(fields.get("model") == BUILD_MODEL, f"{relative}: model must be {BUILD_MODEL}")
            require(fields.get("effort") == EFFORT, f"{relative}: effort must be {EFFORT}")
        else:
            require(fields.get("model") == "inherit", f"{relative}: model must be inherit")
            require("effort" not in fields, f"{relative}: unexpected effort")
        relative = f"template/.codex/agents/{role}.toml"
        data = tomllib.loads(read(root, relative))
        allowed = {"name", "description", "sandbox_mode", "developer_instructions",
                   "model", "model_reasoning_effort"}
        require(not (data.keys() - allowed), f"{relative}: unsupported fields {data.keys() - allowed}")
        require(data.get("name") == role.replace("-", "_"), f"{relative}: name mismatch")
        for key in ("description", "developer_instructions"):
            string(data.get(key), f"{relative}: {key}")
        require(data.get("sandbox_mode") in ("read-only", "workspace-write"),
                f"{relative}: unsupported sandbox_mode")
        if role in READ_ONLY_ROLES:
            require(data.get("sandbox_mode") == "read-only", f"{relative}: role must be read-only")
        # Codex cannot start the build model. Its build roles run on the
        # session model and serve only as the plain-Codex path.
        if role == REVIEW_ROLE:
            require(data.get("model") == REVIEW_MODEL, f"{relative}: model must be {REVIEW_MODEL}")
            require(data.get("model_reasoning_effort") == EFFORT,
                    f"{relative}: model_reasoning_effort must be {EFFORT}")
        else:
            require("model" not in data and "model_reasoning_effort" not in data,
                    f"{relative}: unexpected model pin")
    for host in (".claude", ".agents"):
        for skill in SKILLS:
            relative = f"template/{host}/skills/{skill}/SKILL.md"
            fields = metadata(read(root, relative), relative, skill,
                              {"name", "description", "allowed-tools", "argument-hint", "context", "agent",
                               "user-invocable", "disable-model-invocation", "model"})
            if "agent" in fields:
                require(fields.get("context") == "fork", f"{relative}: agent requires context: fork")
                agent = fields["agent"]
                require(host == ".claude" and (agent == "general-purpose" or
                        (root / f"template/.claude/agents/{agent}.md").is_file()),
                        f"{relative}: missing agent definition {agent}")
    # One file serves both hosts, so allow only fields that both hosts read.
    for skill in GLOBAL_SKILLS:
        relative = f"global/skills/{skill}/SKILL.md"
        metadata(read(root, relative), relative, skill, {"name", "description"})
    # A misnamed file in stacks/ would skip every profile check below.
    for path in sorted((root / "stacks").iterdir()):
        if path.name.startswith("."):
            continue
        require(path.is_file() and re.fullmatch(r"STACK-[A-Z0-9]+\.md", path.name) is not None,
                f"stacks/{path.name}: profile names must match STACK-<NAME>.md")
    profiles = sorted((root / "stacks").glob("STACK-*.md"))
    for profile in profiles:
        text = profile.read_text(encoding="utf-8")
        for command in COMMANDS:
            rows = re.findall(r"^\|\s*`\$" + command + r"`\s*\|\s*`([^`]+)`", text, re.M)
            require(len(rows) == 1 and bool(rows[0].strip()),
                    f"{profile.name}: expected one nonempty {command} command-table row")
        sections = [int(number) for number in re.findall(r"^## (\d+)\. ", text, re.M)]
        require(sections == list(range(16)), f"{profile.name}: expected sections 0-15 in order")
    listed = set(re.findall(r"^\|\s*`(STACK-[A-Z0-9]+\.md)`\s*\|", read(root, "README.md"), re.M))
    actual = {profile.name for profile in profiles}
    require(listed == actual,
            f"README.md: profile table mismatch; missing={sorted(actual - listed)}, "
            f"unexpected={sorted(listed - actual)}")
    routing(root)
    cleanup(root)
    stack_rules(root)


def stack_rules(root):
    """Compare shared stack instructions without comparing host-specific routing."""
    for skill, heading in ((None, "Stacked PRs"), ("implement", "Stacked PRs"),
                           ("project-manager", "Stack reviews"),
                           ("project-manager", "Merge and release")):
        sections = []
        for host, contract in ((".claude", "CLAUDE"), (".agents", "AGENTS")):
            relative = (f"template/{host}/skills/{skill}/SKILL.md" if skill
                        else f"template/{contract}.md")
            parts = re.split(rf"^## {re.escape(heading)}$", read(root, relative), flags=re.M)
            require(len(parts) == 2, f"{relative}: expected one {heading} section")
            section = re.split(r"^## ", parts[1], maxsplit=1, flags=re.M)[0].strip()
            require(section, f"{relative}: empty {heading} section")
            sections.append(section)
        require(sections[0] == sections[1], f"{skill or 'contracts'}: {heading} sections differ")


def cleanup(root):
    """Keep the clean-up rule in both host contracts and in each build or review skill."""
    for relative in CLEANUP_CONTRACTS:
        text = read(root, relative)
        require("\n## Clean-up\n" in text, f"{relative}: missing Clean-up section")
        require("git worktree remove" in text, f"{relative}: Clean-up must name git worktree remove")
    for relative in CLEANUP_FILES:
        require("`$CLEAN_CMD`" in read(root, relative), f"{relative}: missing $CLEAN_CMD clean-up rule")


if __name__ == "__main__":
    try:
        validate(ROOT)
    except (ValueError, OSError, TypeError, AttributeError) as error:
        sys.exit(f"check failed: {error}")
