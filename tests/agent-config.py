#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Verify cross-harness agent configs, symlinks, skill YAML, MCP dedup, and settings parity."""

from __future__ import annotations

import json
import pathlib
import sys
import yaml

HOME = pathlib.Path.home()
DOTFILES = HOME / "Github" / "dotfiles" / "main"
CLAUDE_MD = (DOTFILES / ".claude" / "CLAUDE.md").resolve()
T3_AGY_DIR = HOME / ".t3" / "userdata" / "providers" / "antigravity"
AISDLC_HOME = HOME / ".local" / "share" / "aisdlc-home"

SETTINGS_PARITY_IGNORE = {"apiKeyHelper", "model"}
ENV_PARITY_IGNORE_PREFIXES = ("ANTHROPIC_",)
SECRET_ENV_SUBSTRINGS = ("x-api-key", "sk-", "ghp_", "gho_", "xoxb-", "xoxp-")


def fail(errors: list[str], msg: str) -> None:
    errors.append(msg)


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

    for target in targets:
        if not target.exists():
            fail(errors, f"Missing base prompt: {target}")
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

    if gemini_skills.resolve() != agents_skills.resolve():
        fail(errors, f"{gemini_skills} resolves to {gemini_skills.resolve()}, expected {agents_skills.resolve()}")

    if T3_AGY_DIR.is_dir():
        for profile in sorted(T3_AGY_DIR.iterdir()):
            cfg_skills = profile / "config" / "skills"
            if cfg_skills.exists() or cfg_skills.is_symlink():
                if cfg_skills.resolve() != agents_skills.resolve():
                    fail(errors, f"{cfg_skills} resolves to {cfg_skills.resolve()}, expected {agents_skills.resolve()}")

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

    if AISDLC_HOME.is_dir():
        for rel in (".github/skills", ".github/agents", ".copilot-hooks-plugin/plugin.json", ".copilot-hooks-plugin/hooks/hooks.json"):
            p = AISDLC_HOME / rel
            if not p.exists():
                fail(errors, f"Missing AI-SDLC Copilot wiring: {p}")


def main() -> int:
    errors: list[str] = []
    check_base_prompts(errors)
    check_skills(errors)
    check_settings_and_mcps(errors)
    check_t3_aisdlc(errors)
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("PASS: all agent prompts, skills, settings parity, MCP dedup, and T3 AI-SDLC checks succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
