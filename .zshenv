# ~/.zshenv is a Stow link into the checkout, so the checkout is wherever it resolves.
export DOTFILES=${${(%):-%x}:A:h}
export T3_FORK_CENTRAL_BUILD_CACHE=1  # T3 fork: Vite and Android app build caches live in ~/.cache (PR #254)
# export ZSH_PROFILE=0
_dotfiles_source_dir() {
  local folder file
  local -F start end elapsed total
  local use_epoch=0

  if [[ -n ${ZSH_PROFILE-} ]]; then
    zmodload zsh/datetime 2>/dev/null && use_epoch=1
  fi

  for folder in "$@"; do
    [[ -d $folder ]] || continue
    total=0

    for file in "$folder"/*.zsh(N); do
      [[ -f $file ]] || continue

      if [[ -n ${ZSH_PROFILE-} ]]; then
        if (( use_epoch )); then
          start=$EPOCHREALTIME
          source "$file"
          end=$EPOCHREALTIME
          elapsed=$(( end - start ))
        else
          start=$SECONDS
          source "$file"
          end=$SECONDS
          elapsed=$(( end - start ))
        fi

        total=$(( total + elapsed ))
        printf 'zsh-profile: %.6fs %s\n' "$elapsed" "$file" >&2
      else
        source "$file"
      fi
    done

    if [[ -n ${ZSH_PROFILE-} ]]; then
      printf 'zsh-profile: %.6fs total %s\n' "$total" "$folder" >&2
    fi
  done
}

# Private overlays are sibling containers: <parent>/dotfiles-*/main.
# .zprofile and .zshrc reuse this list.
_dotfiles_roots=("$DOTFILES" "${DOTFILES:h:h}"/dotfiles-*/main(N/))

folders=()
for root in "${_dotfiles_roots[@]}"; do
  folders+=(
    "$root/zshenv/pre-init"
    "$root/zshenv/init"
    "$root/zshenv/post-init"
  )
done
_dotfiles_source_dir "${folders[@]}"
[[ -r "$HOME/.local/bin/env" ]] && source "$HOME/.local/bin/env"
# . "$HOME/.cargo/env"
