#!/usr/bin/env zsh

folders=()
for root in "${_dotfiles_roots[@]}"; do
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

# T3 Code takes its PATH from this shell, and each folder without the program costs a failed start that
# CrowdStrike Falcon also handles. Most programs come from Homebrew, so it goes first. Exceptions: the
# shims must win over its python3, and rustup over its cargo.
if [[ -d /opt/homebrew/bin ]]; then
  first=("$DOTFILES/bin/shims")
  [[ -x $HOME/.cargo/bin/rustup ]] && first+=("$HOME/.cargo/bin")
  first+=(/opt/homebrew/bin)
  path=($first ${path:|first})
  unset first
fi
