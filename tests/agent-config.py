#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Verify cross-harness agent configs, symlinks, skill YAML, MCP dedup, settings parity, and shell hygiene."""

from __future__ import annotations

import json
import pathlib
import shlex
import subprocess
import sys
import yaml

HOME = pathlib.Path.home()
DOTFILES = pathlib.Path(__file__).resolve().parents[1]
QLIK_OVERLAY = DOTFILES.parents[1] / "dotfiles-qlik" / "main"
CLAUDE_MD = (DOTFILES / ".claude" / "CLAUDE.md").resolve()
AGY_SNAPSHOT = (HOME / ".local" / "share" / "antigravity-prompts" / "current").resolve()
T3_AGY_DIR = HOME / ".t3" / "userdata" / "providers" / "antigravity"
AISDLC_HOME = HOME / ".local" / "share" / "aisdlc-home"

SETTINGS_PARITY_IGNORE = {"apiKeyHelper", "model"}
ENV_PARITY_IGNORE_PREFIXES = ("ANTHROPIC_",)
# The claude-proxy installer writes the local proxy client key as `x-api-key: ...` here, so that
# Claude Code keeps the claude.ai login (claude-proxy PR #6). The key only opens the local proxy.
# Revisit if this header ever carries an upstream key.
SECRET_ENV_ALLOWED = {"ANTHROPIC_CUSTOM_HEADERS"}
SECRET_ENV_SUBSTRINGS = ("x-api-key", "sk-", "ghp_", "gho_", "xoxb-", "xoxp-")


def fail(errors: list[str], msg: str) -> None:
    errors.append(msg)


def check_unfolded_dirs(errors: list[str]) -> None:
    for d in (HOME / ".claude", HOME / ".agents"):
        if d.is_symlink() or not d.is_dir():
            fail(errors, f"{d} must be a real directory (not a folded Stow symlink)")
    for forbidden in (
        DOTFILES / ".claude" / "settings.json",
        DOTFILES / ".claude" / "settings.local.json",
        DOTFILES / ".agents",
    ):
        if forbidden.exists() or forbidden.is_symlink():
            fail(errors, f"Runtime path {forbidden} must not live inside dotfiles/main (hijacks work/project configs)")


def check_base_prompts(errors: list[str]) -> None:
    targets = [
        HOME / ".claude" / "CLAUDE.md",
        HOME / ".claude-work" / "CLAUDE.md",
        HOME / ".gemini" / "config" / "GEMINI.md",
        HOME / ".codex" / "AGENTS.md",
        HOME / ".copilot" / "copilot-instructions.md",
    ]
    if T3_AGY_DIR.is_dir():
        for profile in sorted(T3_AGY_DIR.iterdir()):
            cfg = profile / "config"
            if cfg.is_dir():
                targets.append(cfg / "GEMINI.md")
    if (HOME / ".pi" / "agent").is_dir():
        targets.append(HOME / ".pi" / "agent" / "AGENTS.md")

    for target in targets:
        if not target.exists():
            fail(errors, f"Missing base prompt: {target}")
        elif target.name == "GEMINI.md":
            if target.resolve() != AGY_SNAPSHOT / target.name or target.read_bytes() != CLAUDE_MD.read_bytes():
                fail(errors, f"Missing or stale Antigravity prompt: {target}")
        elif target.resolve() != CLAUDE_MD:
            fail(errors, f"Base prompt {target} resolves to {target.resolve()}, expected {CLAUDE_MD}")

    repo_agents = DOTFILES / "AGENTS.md"
    if repo_agents.exists() or repo_agents.is_symlink():
        fail(errors, f"Repo-root {repo_agents} should not exist (all harnesses use global symlinks)")


def parse_skill_frontmatter(skill_md: pathlib.Path, errors: list[str]) -> None:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(errors, f"{skill_md}: missing YAML frontmatter")
        return
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        fail(errors, f"{skill_md}: unterminated YAML frontmatter")
        return
    try:
        meta = yaml.safe_load(parts[0][4:])
    except yaml.YAMLError as exc:
        fail(errors, f"{skill_md}: invalid YAML frontmatter: {exc}")
        return
    if not isinstance(meta, dict) or not meta.get("name") or not meta.get("description"):
        fail(errors, f"{skill_md}: frontmatter must define non-empty name and description")


def check_skills(errors: list[str]) -> None:
    agents_skills = HOME / ".agents" / "skills"
    claude_skills = HOME / ".claude" / "skills"
    gemini_skills = HOME / ".gemini" / "config" / "skills"

    def lists_snapshot(skills_json: pathlib.Path) -> bool:
        # Newer Antigravity harnesses read skill folders from config/skills.json.
        try:
            entries = json.loads(skills_json.read_text()).get("entries", [])
        except (OSError, ValueError, AttributeError):
            return False
        return any(isinstance(e, dict) and isinstance(e.get("path"), str)
                   and pathlib.Path(e["path"]).resolve() == AGY_SNAPSHOT / "skills" for e in entries)

    for directory in [gemini_skills, *(cfg / "skills" for cfg in T3_AGY_DIR.glob("*/config"))]:
        if directory.resolve() != AGY_SNAPSHOT / "skills" and not (
            directory != gemini_skills and lists_snapshot(directory.with_name("skills.json"))
        ):
            fail(errors, f"Antigravity needs a materialized skill tree: {directory}")

    def collect_skills(directory: pathlib.Path) -> set[str]:
        names: set[str] = set()
        if not directory.is_dir():
            fail(errors, f"Missing skills directory: {directory}")
            return names
        for entry in sorted(directory.iterdir()):
            if entry.name.startswith(".") or entry.name == "synced":
                continue
            if entry.is_symlink():
                raw_target = str(entry.readlink())
                if "aisdlc-home" in raw_target:
                    fail(errors, f"AI-SDLC leak in base skills: {entry} -> {raw_target}")
                if not entry.exists():
                    fail(errors, f"Broken skill symlink: {entry} -> {raw_target}")
                    continue
            skill_md = entry.resolve() / "SKILL.md"
            if not skill_md.is_file():
                fail(errors, f"Skill missing SKILL.md: {entry}")
                continue
            parse_skill_frontmatter(skill_md, errors)
            names.add(entry.name)
        return names

    agents_set = collect_skills(agents_skills)
    claude_set = collect_skills(claude_skills)
    gemini_set = collect_skills(gemini_skills)
    if gemini_set != agents_set:
        fail(errors, f"Antigravity skills differ: {sorted(gemini_set ^ agents_set)}")
    if subprocess.run([DOTFILES / "bin/sync-agents", "--check-antigravity"]).returncode:
        fail(errors, "Antigravity snapshot verification failed")
    # Both installs can miss the same new skill. External skills depend on separate installations.
    for source in (DOTFILES / "skills").iterdir():
        if source.is_symlink() or source.name.startswith(".") or not (source / "SKILL.md").is_file():
            continue
        for directory in (agents_skills, claude_skills):
            installed = directory / source.name
            if installed.resolve() != source.resolve():
                fail(errors, f"Shared skill {installed} must resolve to {source}")
    if agents_set != claude_set:
        fail(
            errors,
            f"Skill set mismatch: only in ~/.agents/skills={sorted(agents_set - claude_set)}, "
            f"only in ~/.claude/skills={sorted(claude_set - agents_set)}",
        )

    copilot_skills = HOME / ".copilot" / "skills"
    if copilot_skills.is_dir():
        overlap = {e.name for e in copilot_skills.iterdir() if not e.name.startswith(".")} & agents_set
        if overlap:
            fail(errors, f"Copilot personal skills duplicate ~/.agents/skills: {sorted(overlap)}")

    claude_agents = HOME / ".claude" / "agents"
    if claude_agents.is_dir():
        for entry in claude_agents.iterdir():
            if entry.is_symlink() and "aisdlc-home" in str(entry.readlink()):
                fail(errors, f"AI-SDLC agent leak in base: {entry}")


def check_settings_and_mcps(errors: list[str]) -> None:
    p_path = HOME / ".claude" / "settings.json"
    w_path = HOME / ".claude-work" / "settings.json"
    if not (p_path.is_file() and w_path.is_file()):
        fail(errors, "Missing Claude or Claude Work settings.json")
        return

    p = json.loads(p_path.read_text(encoding="utf-8"))
    w = json.loads(w_path.read_text(encoding="utf-8"))

    for label, cfg in (("claude", p), ("claude-work", w)):
        env = cfg.get("env", {})
        for k, v in env.items():
            if k in SECRET_ENV_ALLOWED:
                continue
            lowered = f"{k}={v}".lower()
            for needle in SECRET_ENV_SUBSTRINGS:
                if needle in lowered:
                    fail(errors, f"Plaintext secret pattern {needle!r} in {label} settings env[{k!r}]")
        if "environment" in cfg.get("autoMode", {}):
            fail(errors, f"Stale autoMode.environment present in {label} settings.json")

    def normalized(cfg: dict) -> dict:
        out = {k: v for k, v in cfg.items() if k not in SETTINGS_PARITY_IGNORE}
        if "env" in out and isinstance(out["env"], dict):
            out["env"] = {
                k: v for k, v in out["env"].items() if not k.startswith(ENV_PARITY_IGNORE_PREFIXES)
            }
        return out

    np, nw = normalized(p), normalized(w)
    if np != nw:
        diff_keys = sorted((set(np) | set(nw)) - {k for k in np if np.get(k) == nw.get(k)})
        fail(errors, f"Claude vs Claude Work settings drift on keys: {diff_keys}")

    # Check duplicate MCP URLs per profile (user mcpServers + enabled official plugins)
    for label, cfg_path, json_path in [
        ("claude", p_path, HOME / ".claude.json"),
        ("claude-work", w_path, HOME / ".claude-work" / ".claude.json"),
    ]:
        if not json_path.is_file():
            continue
        user_mcps = json.loads(json_path.read_text(encoding="utf-8")).get("mcpServers", {})
        urls: dict[str, list[str]] = {}
        for name, spec in user_mcps.items():
            url = spec.get("url")
            if url:
                urls.setdefault(url, []).append(f"user:{name}")
        enabled = json.loads(cfg_path.read_text(encoding="utf-8")).get("enabledPlugins", {})
        cache_root = HOME / ".claude" / "plugins" / "cache"
        if cache_root.is_dir():
            for plugin_key, is_on in enabled.items():
                if not is_on or "@" not in plugin_key:
                    continue
                pname, market = plugin_key.split("@", 1)
                for mcp_file in sorted((cache_root / market / pname).glob("*/.mcp.json")):
                    mdata = json.loads(mcp_file.read_text(encoding="utf-8"))
                    servers = mdata.get("mcpServers", mdata) if isinstance(mdata, dict) else {}
                    for sname, sspec in servers.items():
                        if isinstance(sspec, dict) and sspec.get("url"):
                            urls.setdefault(sspec["url"], []).append(f"plugin:{plugin_key}:{sname}")
                    break
        for url, sources in urls.items():
            if len(sources) > 1:
                fail(errors, f"Duplicate MCP URL in {label}: {url} registered by {sources}")


def check_t3_aisdlc(errors: list[str]) -> None:
    t3_path = HOME / ".t3" / "userdata" / "settings.json"
    if not t3_path.is_file():
        return
    pis = json.loads(t3_path.read_text(encoding="utf-8")).get("providerInstances", {})
    for key in ("claudeWorkAisdlc", "copilotAisdlc"):
        if key not in pis or not pis[key].get("enabled"):
            fail(errors, f"Missing or disabled T3 provider instance: {key}")

    launch_args = shlex.split(pis.get("claudeWorkAisdlc", {}).get("config", {}).get("launchArgs", ""))
    if "--settings" in launch_args:
        idx = launch_args.index("--settings")
        if idx + 1 >= len(launch_args):
            fail(errors, "claudeWorkAisdlc --settings has no value")
        else:
            s_path = pathlib.Path(launch_args[idx + 1])
            if not s_path.is_file():
                fail(errors, f"claudeWorkAisdlc --settings file missing: {s_path}")
            else:
                try:
                    json.loads(s_path.read_text(encoding="utf-8"))
                except json.JSONDecodeError as exc:
                    fail(errors, f"claudeWorkAisdlc --settings invalid JSON: {exc}")

    if AISDLC_HOME.is_dir():
        agents_link = AISDLC_HOME / ".github" / "agents"
        if not agents_link.is_dir():
            fail(errors, f"Missing AI-SDLC Copilot agents dir: {agents_link}")
        plugin_json = AISDLC_HOME / ".copilot-hooks-plugin" / "plugin.json"
        hooks_json = AISDLC_HOME / ".copilot-hooks-plugin" / "hooks" / "hooks.json"
        for p in (plugin_json, hooks_json):
            if not p.is_file():
                fail(errors, f"Missing AI-SDLC Copilot plugin file: {p}")
            else:
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                    if p == hooks_json and not any(data.get("hooks", {}).values()):
                        fail(errors, f"Merged AI-SDLC Copilot hooks file has zero hooks: {p}")
                except json.JSONDecodeError as exc:
                    fail(errors, f"Invalid JSON in {p}: {exc}")


def check_shell_and_stow(errors: list[str]) -> None:
    # Non-interactive zsh must stay free of work/personal secrets
    res = subprocess.run(
        ["env", "-i", f"HOME={HOME}", "PATH=/usr/bin:/bin", "/bin/zsh", "-c",
         'printf "%s|%s|%s" "${GITHUB_TOKEN:+SET}" "${ATUIN_PASSWORD:+SET}" "${SNOWFLAKE_PASSWORD:+SET}"'],
        capture_output=True, text=True, check=False,
    )
    if res.returncode != 0 or res.stdout != "||":
        fail(errors, f"Non-interactive zsh leaked secrets or failed: rc={res.returncode} out={res.stdout!r} err={res.stderr!r}")

    # bash -e with CLAUDECODE=1 must source ~/.bashrc cleanly
    res_bash = subprocess.run(
        ["env", "-i", f"HOME={HOME}", "PATH=/usr/bin:/bin", "CLAUDECODE=1", f"BASH_ENV={HOME / '.bashrc'}",
         "/bin/bash", "-e", "-c", "true"],
        capture_output=True, text=True, check=False,
    )
    if res_bash.returncode != 0:
        fail(errors, f"bash -e failed under BASH_ENV=~/.bashrc: rc={res_bash.returncode} err={res_bash.stderr!r}")

    result = subprocess.run(
        ["git", "config", "--file", str(DOTFILES / ".gitconfig"), "--no-includes", "--get-all", "maintenance.repo"],
        capture_output=True,
    )
    if result.returncode != 1:
        fail(errors, "Keep maintenance.repo in ~/.config/git/maintenance.inc and check .gitconfig syntax")

    # Stow dry-run must exit 0
    res_stow = subprocess.run(
        ["make", "-C", str(DOTFILES), "stow-dry-run"],
        capture_output=True, text=True, check=False,
    )
    if res_stow.returncode != 0:
        fail(errors, f"make stow-dry-run failed (rc={res_stow.returncode}): {res_stow.stderr.strip()}")


# Markers of work-only content. Such files belong in the dotfiles-qlik overlay, not in this public repo.
# Revisit the list when a new employer, domain or private service appears.
# Built from parts so this file does not match itself.
WORK_MARKERS = ("qlik" + "tech", "@qlik" + ".com")


def check_no_work_content(errors: list[str]) -> None:
    listed = subprocess.run(
        ["git", "-C", str(DOTFILES), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True, check=True,
    ).stdout.decode().split("\0")
    for name in filter(None, listed):
        path = DOTFILES / name
        if not path.is_file() or path.is_symlink():
            continue
        try:
            text = path.read_text(encoding="utf-8").lower()
        except (UnicodeDecodeError, OSError):
            continue
        found = [marker for marker in WORK_MARKERS if marker in text]
        if found:
            fail(errors, f"Work content {found} in public dotfiles file {name}: move it to {QLIK_OVERLAY}")


def check_agent_clis_from_npm(errors: list[str]) -> None:
    # The Homebrew codex cask lags behind npm and shadows it on PATH (see bin/install-agent-clis).
    cask = subprocess.run(["brew", "list", "--cask", "codex"], capture_output=True, check=False)
    if cask.returncode == 0:
        fail(errors, "Homebrew codex cask is installed: run bin/install-agent-clis (codex comes from npm)")


def main() -> int:
    errors: list[str] = []
    check_agent_clis_from_npm(errors)
    check_no_work_content(errors)
    check_unfolded_dirs(errors)
    check_base_prompts(errors)
    check_skills(errors)
    if subprocess.run([DOTFILES / "bin/sync-agents", "--check-settings"]).returncode:
        fail(errors, "Managed agent preferences differ from the installed settings")
    check_settings_and_mcps(errors)
    check_t3_aisdlc(errors)
    check_shell_and_stow(errors)
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("PASS: all agent prompts, unfolded dirs, skills, settings parity, MCP dedup, T3 AI-SDLC, shell hygiene, and Stow checks succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
