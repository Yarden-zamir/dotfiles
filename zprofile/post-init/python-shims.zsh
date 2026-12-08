# macOS path_helper reorders PATH after zshenv, so login shells add the shims again here.
# Agents must use uv, not python or pip (bin/shims/python3 explains the rule and its limits).
typeset -gU path
path=("$DOTFILES/bin/shims" $path)
