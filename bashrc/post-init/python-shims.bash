# Agents must use uv, not python or pip (bin/shims/python3 explains the rule and its limits).
case ":$PATH:" in *":$DOTFILES/bin/shims:"*) ;; *) export PATH="$DOTFILES/bin/shims:$PATH" ;; esac
