# kitshn zsh completion. Cached until the installed binary changes to keep shell startup fast.
# Runs after compinit (pre-init), so register the function explicitly.
() {
    (( $+commands[kitshn] )) || return 0
    local cache=${XDG_CACHE_HOME:-$HOME/.cache}/zsh/completions
    local file=$cache/_kitshn
    if [[ ! -s $file || $file -ot $commands[kitshn] ]]; then
        mkdir -p "$cache" && kitshn completion zsh >| "$file"
    fi
    fpath=("$cache" $fpath)
    autoload -Uz _kitshn && compdef _kitshn kitshn
}
