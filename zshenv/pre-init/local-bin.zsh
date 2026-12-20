# Make user-installed tools available to CLI providers without shadowing existing commands.
# Interactive shells move it to the front in zshrc/pre-init/local-bin.zsh.
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$PATH:$HOME/.local/bin" ;; esac
