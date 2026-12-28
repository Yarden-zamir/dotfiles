# No sample hooks in new repositories, also where a test ignores ~/.gitconfig (init.templateDir there).
# bashrc/init/git-template.bash does the same for coding agents. `git init --template=<folder>` still works.
export GIT_TEMPLATE_DIR=
