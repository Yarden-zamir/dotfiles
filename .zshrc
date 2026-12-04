#!/usr/bin/env zsh

export DOTFILES="$HOME/Github/dotfiles/main"

folders=()
for root in "$DOTFILES" "$HOME"/Github/dotfiles-*/main(N/); do
  folders+=(
    "$root/zshrc/pre-init"
    "$root/zshrc/init"
    "$root/zshrc/post-init"
  )
done
_dotfiles_source_dir "${folders[@]}"

# Interactive personal secrets (e.g. Atuin sync). Work secrets stay opt-in via with-qlik-secrets.
[[ -r "$HOME/.config/secrets/personal.zsh" ]] && source "$HOME/.config/secrets/personal.zsh"

# Optional Bun toolchain (used on Linux servers and machines with ~/.bun).
if [[ -d "$HOME/.bun" ]]; then
  export BUN_INSTALL="$HOME/.bun"
  export PATH="$BUN_INSTALL/bin:$PATH"
  [[ -s "$BUN_INSTALL/_bun" ]] && source "$BUN_INSTALL/_bun"
fi
