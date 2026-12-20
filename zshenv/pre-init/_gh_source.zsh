# gh-source keeps plugin repos under GH_SOURCE_ROOT. When the dotfiles container
# sits in an owner folder there (<root>/<owner>/dotfiles), use owner folders for
# plugins too. An explicit GH_SOURCE_LAYOUT wins.
_gh_source_root=${${GH_SOURCE_ROOT:-$HOME/Github}:A}
if [[ -z ${GH_SOURCE_LAYOUT+x} && ${DOTFILES:h:h:h} == "$_gh_source_root" ]]; then
  export GH_SOURCE_LAYOUT=owner
fi
# gh-source is stored the way it stores other repos.
if [[ ${GH_SOURCE_LAYOUT-} == owner ]]; then
  source "$_gh_source_root/Yarden-zamir/gh-source/gh-source.zsh"
else
  source "$_gh_source_root/gh-source/gh-source.zsh"
fi
unset _gh_source_root
# for most users this will be $HOMEBREW_PREFIX/opt/gh-source/share/gh-source/gh-source.zsh
# https://github.com/yarden-zamir/gh-source
