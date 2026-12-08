# Interactive shells: use uv instead of python and pip. `command python3` bypasses.
# Scripts never see these functions; agents are covered by bin/shims.
for _uv_cmd in python python3 pip pip3; do
  eval "$_uv_cmd() { echo '$_uv_cmd: use uv (uv run, uv run python, uv add, uv tool install). Bypass: command $_uv_cmd' >&2; return 1; }"
done
unset _uv_cmd
