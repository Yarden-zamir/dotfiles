"""Run from fresh-home.sh only. The fixture owns all settings below."""
import json
from pathlib import Path
import subprocess
import sys
import tomllib

home = Path.home()
overlay = Path(sys.argv[1])
repo = Path.cwd()
# Only inside the fixture: this checkout under HOME, the overlay a sibling container.
assert repo.is_relative_to(home.resolve()) and overlay.resolve().parents[1] == repo.parents[1]
sync = "./bin/sync-agents"


def run(*args, fails=False):
    result = subprocess.run([sync, *args], capture_output=True, text=True)
    assert (result.returncode != 0) == fails, result.stderr
    return result.stderr if fails else result.stdout


claude = home / ".claude/settings.json"
work = home / ".claude-work/settings.json"
copilot = home / ".copilot/settings.json"
pi = home / ".pi/agent/settings.json"
codex = home / ".codex/config.toml"
extension = pi.parent / "extensions/dotfiles-mcp.ts"
assert not work.exists() and not extension.exists()
assert json.loads(run("--t3-mcp")) == {}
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
    "claudeDeniedServers": ["example"],
    "claudeDisabledPlugins": ["sample@synced"],
    "mcp": {"example": launcher.name},
}))
synced = home / ".claude/skills/synced"
synced.mkdir()
claude.write_text(json.dumps({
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
[[skills.config]]
name = "local"
enabled = true
[[skills.config]]
name = "pdf"
enabled = true
''')
run("--check-settings", fails=True)
run()
assert json.loads(run("--t3-mcp")) == {"example": {"command": str(launcher.resolve()), "enabled": True}}
assert str(launcher.resolve()) in extension.read_text()
assert work.with_name("skills").samefile(home / ".claude/skills")
for profile in (claude, work, aisdlc):
    data = json.loads(profile.read_text())
    assert data["enableArtifact"] is False
    assert data["autoCompactWindow"] == 800_000
    assert data["permissions"]["deny"] == (["WebFetch", "Artifact"] if profile == claude else ["Artifact"])
assert set(json.loads(aisdlc.read_text())) == {"enableArtifact", "permissions", "autoCompactWindow"}
assert json.loads(claude.read_text())["modelSettings"] == {"b": {"effortLevel": "low"}}
for profile in (claude, work):
    data = json.loads(profile.read_text())
    assert {"serverName": "example"} in data["deniedMcpServers"]
    assert data["enabledPlugins"]["sample@synced"] is False
    assert data["skillOverrides"]["pdf"] == "off"
    assert data["skillOverrides"]["anthropic-skills:pdf"] == "off"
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
files = (claude, work, aisdlc, pi, copilot, codex, extension)
before = {p: p.read_bytes() for p in files}
run()
run("--check-settings")
assert before == {p: p.read_bytes() for p in files}
assert all(p.stat().st_mode & 0o077 == 0 for p in files)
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
extension.write_text("// local")
assert "unmanaged extension" in run(fails=True)
assert extension.read_text() == "// local"
extension.write_bytes(before[extension])
policy.write_text('{"mcp":{"invalid":"../outside"}}')
assert "Invalid or duplicate" in run(fails=True)
policy.write_text('{"mcp":{"invalid":false}}')
assert "relative executable" in run(fails=True)
policy.unlink()
run()
assert str(launcher.resolve()) not in extension.read_text()
