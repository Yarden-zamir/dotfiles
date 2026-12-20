# gh-source is a sibling of the dotfiles container. When that container sits in
# an owner folder (~/Github/<owner>/dotfiles), store plugins the same way.
[[ ${DOTFILES:h:h} == ${${GH_SOURCE_ROOT:-$HOME/Github}:A} ]] || export GH_SOURCE_LAYOUT=owner
source "${DOTFILES:h:h}/gh-source/gh-source.zsh"
# for most users this will be $HOMEBREW_PREFIX/opt/gh-source/share/gh-source/gh-source.zsh
# https://github.com/yarden-zamir/gh-source
