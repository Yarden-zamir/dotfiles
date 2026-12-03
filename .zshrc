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
