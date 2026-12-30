# Java 21, as zshenv/init/java.zsh sets it for zsh and explains.
if [[ -z ${JAVA_HOME-} && -d /opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home ]]; then
  export JAVA_HOME=/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home
fi
