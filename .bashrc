# Bash for coding agents. Interactive use stays in zsh.
# BASH_ENV loads this file for every bash script, so skip it outside agents.
[[ $- == *i* || -n ${CLAUDECODE-}${COPILOT_CLI-} ]] || return 0

# Agents usually inherit $DOTFILES from zsh. Otherwise ~/.bashrc is a Stow
# link into the checkout, so resolve it.
if [[ ! -f ${DOTFILES-}/.bashrc ]]; then
    DOTFILES=$(readlink -f "${BASH_SOURCE[0]}")
    DOTFILES=${DOTFILES%/*}
fi
DOTFILES=${DOTFILES%/}
export DOTFILES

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

# Private overlays are sibling containers: <parent>/dotfiles-*/main.
for root in "$DOTFILES" "${DOTFILES%/*/*}"/dotfiles-*/main; do
    [[ -d $root ]] || continue
    _dotfiles_source_dir \
        "$root/bashrc/pre-init" \
        "$root/bashrc/init" \
        "$root/bashrc/post-init"
done
