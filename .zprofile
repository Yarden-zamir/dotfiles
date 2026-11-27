# The following lines were added by Docker Desktop to add commands to your PATH.
export PATH="$PATH:/Users/kcw/.docker/bin"
# End of Docker Desktop section.

folders=(
  "$DOTFILES/zprofile/pre-init"
  "$DOTFILES/zprofile/init"
  "$DOTFILES/zprofile/post-init"
)
_dotfiles_source_dir "${folders[@]}"
