---
name: uv-python
description: "Never invoke python, python3 or pip directly: a shim blocks them for agents. Use uv for Python projects, tools, dependencies and ad hoc calculations, parsing, file transformations or checks that need more than a trivial shell command."
license: MIT
---

# Choose the input and environment

Use uv throughout. Run Python source with `uv run -` or `uv run file.py`. Keep interpreter and package management behind uv. Use a quoted heredoc for a short calculation. Add `--no-project` when the enclosing project must stay untouched. Add `--with <package>` for a temporary dependency.

```sh
uv run --no-project - <<'PY'
import json
print(json.loads('{"a":1,"b":2}')["b"])
PY
```

When a producer pipes data into the program, reserve stdin for the data. Put the source in a temporary script in a private scratch directory. For example, save this as `read-json.py`.

```python
import json, sys
print(json.load(sys.stdin)["b"])
```

```sh
printf '%s\n' '{"a":1,"b":2}' | uv run --no-project read-json.py
```

Expect `2`. Remove your scratch files after use. For a file input you can also pass the path as an argument to a heredoc script.

- **Project** — Read `pyproject.toml` and CI. Use `uv add`, `uv remove`, `uv lock`, `uv sync` and `uv run`. Keep the generated lockfile intact for verification with `--locked`. Use the project’s test and publish commands within scope.
- **Reusable script** — Use `uv init --script` and `uv add --script` for PEP 723 metadata. Run it with `uv run file.py`.
- **Tool** — Use `uvx` for isolated utilities, including `uvx ruff check` and `uvx ty check`. Run project tools such as pytest through `uv run`.
- **Legacy environment** — Use `uv venv` and `uv pip` only when the project cannot use uv’s project mode.

Use assertions for tests and internal invariants. Validate required external inputs explicitly so optimized execution preserves the check.
