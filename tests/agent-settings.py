"""Run from fresh-home.sh only. The fixture owns all settings below."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib

home = Path.home()
overlay = Path(sys.argv[1])
repo = Path.cwd()
# Only inside the fixture: this checkout under HOME, the overlay a sibling container.
assert repo.is_relative_to(home.resolve()) and overlay.resolve().parents[1] == repo.parents[1]
sync = "./bin/sync-agents"

# fresh-home.sh puts this folder first in PATH, with a stand-in for cmcp.
tools = home / "tools"
(tools / "claude").write_text('''#!/usr/bin/env python3
import json, os, pathlib, sys
assert sys.argv[1:6] == ["mcp", "add", "--scope", "user", "--transport"] and sys.argv[8] == "--"
assert "CLAUDE_CONFIG_DIR" not in os.environ
path = pathlib.Path.home() / ".claude.json"
data = json.loads(path.read_text())
data["mcpServers"][sys.argv[7]] = {"type": sys.argv[6], "target": sys.argv[9:]}
path.write_text(json.dumps(data))
''')


def cmcp_version(version):
    (tools / "cmcp").write_text(f"#!/bin/sh\necho claude-mcp-call {version}\n")
    (tools / "cmcp").chmod(0o700)


(tools / "claude").chmod(0o700)
os.environ["CLAUDE_CONFIG_DIR"] = str(home / "other")


def run(*args, fails=False):
    result = subprocess.run([sync, *args], capture_output=True, text=True)
    assert (result.returncode != 0) == fails, result.stderr
    return result.stderr if fails else result.stdout


claude = home / ".claude/settings.json"
work = home / ".claude-work/settings.json"
copilot = home / ".copilot/settings.json"
pi = home / ".pi/agent/settings.json"
codex = home / ".codex/config.toml"
cmcp = home / ".config/claude-mcp-call/config.json"
login = home / ".claude.json"
extension = pi.parent / "extensions/dotfiles-mcp.ts"
assert not work.exists() and not extension.exists()
assert json.loads(cmcp.read_text())["servers"] == ["atuin", "cloudflare", "chrome"]
assert len(json.loads(copilot.read_text())["disabledSkills"]) == 8
assert json.loads(claude.read_text())["skillOverrides"]["morning"] == "off"
assert len(json.loads(pi.read_text())["skills"]) == 10
run("--check-settings")

launcher = overlay / "example-launcher"
launcher.write_text("#!/bin/sh\nexit 1\n")
launcher.chmod(0o700)
policy = overlay / "agent-settings.json"
policy.write_text(json.dumps({
    "claudeWork": True,
    "cmcp": {"example": {}, "mail": {"readOnly": True, "readTools": ["mail_search"]}},
    "claudeDisabledPlugins": ["sample@synced"],
    "mcp": {"example": launcher.name},
}))
login.write_text('{"mcpServers": {"atuin": {"command": "atuin"}}, "other": 1}')
cmcp.write_text('{"aliases": {"m": "mail"}, "servers": ["removed"], "read_only": {"allow": ["removed"]}}')
synced = home / ".claude/skills/synced"
synced.mkdir()
claude.write_text(json.dumps({
    "deniedMcpServers": [{"serverName": "claude.ai Mail"}, {"serverName": "local"}, {"serverUrl": "https://example.invalid"}],
    "model": "custom", "skillOverrides": {"local": "on", "pdf": "on"},
    "enableArtifact": True, "permissions": {"defaultMode": "bypassPermissions", "deny": ["WebFetch"]},
    "modelSettings": {"a": {"autoCompactWindow": 1000000}, "b": {"autoCompactWindow": 1000000, "effortLevel": "low"}},
}))
aisdlc = home / ".claude-work-aisdlc/settings.json"
aisdlc.parent.mkdir()
copilot.write_text('{"disabledSkills":["local","pr-stack"],"disabledMcpServers":["local"]}')
pi.write_text('{"skills":["local"],"theme":"custom"}')
codex.write_text('''# preserve
[plugins."pdf@openai-primary-runtime"]
enabled = true
other = 3
[apps._default]
enabled = true
[apps.connector_other]
note = "kept"
[[skills.config]]
name = "local"
enabled = true
[[skills.config]]
name = "pdf"
enabled = true
''')
run("--check-settings", fails=True)
run()
assert not extension.exists()
assert work.with_name("skills").samefile(home / ".claude/skills")
for profile in (claude, work, aisdlc):
    data = json.loads(profile.read_text())
    assert data["enableArtifact"] is False
    assert data["autoCompactWindow"] == 950_000
    assert data["permissions"]["deny"] == (["WebFetch", "Artifact"] if profile == claude else ["Artifact"])
assert set(json.loads(aisdlc.read_text())) == {"enableArtifact", "permissions", "autoCompactWindow"}
assert json.loads(claude.read_text())["modelSettings"] == {"b": {"effortLevel": "low"}}
for profile in (claude, work):
    data = json.loads(profile.read_text())
    assert data["disableClaudeAiConnectors"] is True
    kept = [{"serverName": "local"}, {"serverUrl": "https://example.invalid"}] if profile == claude else []
    assert data["deniedMcpServers"] == kept + [{"serverName": n} for n in ("claude-artifacts", "atuin", "cloudflare", "example")]
    assert data["enabledPlugins"]["sample@synced"] is False
    assert data["skillOverrides"]["pdf"] == "off"
    assert data["skillOverrides"]["anthropic-skills:pdf"] == "off"
assert json.loads(login.read_text()) == {"other": 1, "mcpServers": {
    "atuin": {"command": "atuin"},  # an existing entry stays as it is
    "cloudflare": {"type": "http", "target": ["https://mcp.cloudflare.com/mcp"]},
    "example": {"type": "stdio", "target": [str(launcher.resolve())]},
}}
assert json.loads(cmcp.read_text()) == {
    "aliases": {"m": "mail"}, "default_profile": "default", "show_hidden": True,
    "servers": ["atuin", "cloudflare", "chrome", "example", "mail"],
    "read_only": {"servers": ["mail"], "allow": ["mail_search"]},
}
assert json.loads(claude.read_text())["model"] == "custom"
assert json.loads(claude.read_text())["permissions"]["defaultMode"] == "bypassPermissions"
if Path("/opt/homebrew/bin/bash").is_file():
    assert json.loads(claude.read_text())["env"]["CLAUDE_CODE_SHELL"] == "/opt/homebrew/bin/bash"
assert json.loads(claude.read_text())["skillOverrides"]["local"] == "on"
data = json.loads(copilot.read_text())
assert len(set(data["disabledSkills"])) == len(data["disabledSkills"]) == 9
assert data["disabledMcpServers"] == ["local", "github-mcp-server"]
assert data["bashEnv"] is True
data = json.loads(pi.read_text())
assert data["theme"] == "custom" and data["skills"][:2] == [str(synced), "local"]
assert "!**/.claude/skills/synced/*/pdf/SKILL.md" in data["skills"]
assert not any("deep-research" in s for s in data["skills"])
config = tomllib.loads(codex.read_text())
assert codex.read_text().startswith("# preserve")
assert config["plugins"]["pdf@openai-primary-runtime"] == {"enabled": False, "other": 3}
entries = config["skills"]["config"]
assert len(entries) == 11 and entries[0] == {"name": "local", "enabled": True}
assert all(not entry["enabled"] for entry in entries[1:])
assert any(entry["name"] == "google-drive:google-docs" for entry in entries)
assert config["apps"] == {
    "_default": {"enabled": False}, "connector_openai_audiogen": {"enabled": True},
    "connector_openai_video_tool": {"enabled": True}, "connector_other": {"note": "kept"},
}
files = (claude, work, aisdlc, pi, copilot, codex, cmcp, login)
before = {p: p.read_bytes() for p in files}
run()
run("--check-settings")
assert before == {p: p.read_bytes() for p in files}
assert all(p.stat().st_mode & 0o077 == 0 for p in files if p != login)
# The sign-in sees only its own server, also when it fails, and the server is hidden again afterwards.
claude_stub = (tools / "claude").read_text()
for code in (0, 1):
    (tools / "claude").write_text(f"""#!/bin/sh
[ "$*" = "mcp login cloudflare --no-browser" ] && [ -z "$CLAUDE_CONFIG_DIR" ] || exit 9
cp "$HOME/.claude/settings.json" "$HOME/during.json"
exit {code}
""")
    result = subprocess.run(["./bin/cmcp-login", "cloudflare", "--no-browser"], capture_output=True, text=True)
    assert result.returncode == code, result.stderr
    during, after = (json.loads(p.read_text())["deniedMcpServers"] for p in (home / "during.json", claude))
    assert {"serverName": "cloudflare"} not in during and {"serverName": "atuin"} in during
    assert {"serverName": "cloudflare"} in after and len(after) == len(during) + 1
    assert after == json.loads(before[claude])["deniedMcpServers"]
    assert claude.stat().st_mode & 0o077 == 0
(tools / "claude").write_text(claude_stub)
claude.write_bytes(before[claude])
# An own build wins over Homebrew's: the newest one, for Claude's shell and in PATH. A folder without the program does not count.
opt = home / ".local/opt"
for folder in ("bash-5.3.9", "bash-5.3.20"):
    (opt / folder / "bin").mkdir(parents=True)
    (opt / folder / "bin/bash").write_text("#!/bin/sh\n")
    (opt / folder / "bin/bash").chmod(0o700)
(opt / "bash-9.0").mkdir()
newest = opt / "bash-5.3.20/bin/bash"
shim = repo / "bin/shims/bash"
state = home / ".local/state/own-builds"
state.mkdir(parents=True)
run("--check-settings", fails=True)
assert "No update check" in run(fails=True)
(state / "ok").touch()
run()
assert json.loads(claude.read_text())["env"]["CLAUDE_CODE_SHELL"] == str(newest)
assert shim.readlink() == newest and not (shim.parent / "git").is_symlink()
run("--check-settings")
# Its updates must run: a failed one, or none for a week, is an error that does not stop the rest of the sync.
state.joinpath("failed").write_text("bash: 5.4 does not build")
assert "bash: 5.4 does not build" in run(fails=True) and "bash: 5.4" in run("--check-settings", fails=True)
state.joinpath("failed").unlink()
os.utime(state / "ok", (0, 0))
assert "No update check" in run("--check-settings", fails=True)
(state / "ok").touch()
(opt / "mystery-1.0").mkdir()
assert "No updates for mystery-1.0" in run("--check-settings", fails=True)
shutil.rmtree(opt)
run("--check-settings", fails=True)
run()
assert not shim.is_symlink()
claude.write_bytes(before[claude])
# An old cmcp refuses the config, so nothing may be hidden or written yet.
cmcp_version("1.1.0")
claude.write_text("{}")
assert "too old" in run(fails=True)
assert claude.read_text() == "{}" and cmcp.read_bytes() == before[cmcp]
claude.write_bytes(before[claude])
cmcp_version("1.10.0")
for bad in ('{"disabledSkills":"invalid"}', '{'):
    copilot.write_text(bad)
    run(fails=True)
    assert copilot.read_text() == bad
copilot.unlink()
copilot.symlink_to(claude)
assert "linked config" in run(fails=True)
assert claude.read_bytes() == before[claude]
copilot.unlink()
copilot.write_bytes(before[copilot])

# What earlier versions gave Pi goes away. The check notices it first.
pi_servers = pi.parent / "mcp.json"
extension.parent.mkdir(exist_ok=True)
extension.write_text("// Generated by sync-agents. Edit the overlay agent-settings.json.\npi.registerMcpServer()")
assert "own MCP servers" in run("--check-settings", fails=True)
pi_servers.symlink_to(repo / ".pi/agent/mcp.json")
run()
assert not extension.exists() and not pi_servers.is_symlink()
# A server of Codex, Pi or T3 itself is refused by name and left in place. An empty list is fine.
t3 = home / ".t3/userdata/settings.json"
for path, text in (
    (codex, before[codex].decode() + '\n[mcp_servers.sneaky]\ncommand = "x"\n'),
    (pi_servers, '{"mcpServers": {"sneaky": {"command": "x"}}}'),
    (t3, '{"mcpServers": {"sneaky": {"command": "x"}}}'),
    (extension, 'pi.registerMcpServer("sneaky", {})'),
):
    path.write_text(text)
    for args in ((), ("--check-settings",)):
        error = run(*args, fails=True)
        assert "only through cmcp" in error and str(path) in error, error
    assert path.read_text() == text
    path.write_bytes(before[path]) if path in before else path.unlink()
codex.write_bytes(before[codex] + b'\n[mcp_servers.node_repl]\ncommand = "x"\n')  # the Codex app's own
run("--check-settings")
codex.write_bytes(before[codex])
for path in (pi_servers, t3):
    path.write_text('{"mcpServers": {}}')
run("--check-settings")
policy.write_text('{"mcp":{"invalid":"../outside"}}')
assert "Invalid or duplicate" in run(fails=True)
policy.write_text('{"mcp":{"invalid":false}}')
assert "relative executable" in run(fails=True)
for bad in ('{"cmcp":{"atuin":{}}}', '{"cmcp":{"mail":{"readOnly":"yes"}}}', '{"cmcp":{"mail":{"readonly":true}}}'):
    policy.write_text(bad)
    assert "cmcp server" in run(fails=True)
policy.unlink()
run()
assert json.loads(cmcp.read_text())["servers"] == ["atuin", "cloudflare", "chrome"]
