# The following lines were added by Docker Desktop to add commands to your PATH.
export PATH="$PATH:/Users/kcw/.docker/bin"
# End of Docker Desktop section.

folders=()
for root in "$DOTFILES" "$HOME"/Github/dotfiles-*/main(N/); do
  folders+=(
    "$root/zprofile/pre-init"
    "$root/zprofile/init"
    "$root/zprofile/post-init"
  )
done
_dotfiles_source_dir "${folders[@]}"
