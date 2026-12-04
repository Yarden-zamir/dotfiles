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
