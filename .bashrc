# Bash for coding agents. Interactive use stays in zsh.
# BASH_ENV loads this file for every bash script, so skip it outside agents.
[[ $- == *i* || -n ${CLAUDECODE-}${COPILOT_CLI-} ]] || return 0

export DOTFILES="$HOME/Github/dotfiles/main"

_dotfiles_source_dir() {
    local folder file
    for folder in "$@"; do
        [[ -d $folder ]] || continue
        for file in "$folder"/*.bash; do
            [[ -f $file ]] || continue
            source "$file"
        done
    done
}

for root in "$DOTFILES" "$HOME"/Github/dotfiles-*/main; do
    [[ -d $root ]] || continue
    _dotfiles_source_dir \
        "$root/bashrc/pre-init" \
        "$root/bashrc/init" \
        "$root/bashrc/post-init"
done
