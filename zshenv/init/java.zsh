# Cap every JVM (sbt, Gradle, test forks) at 6 of 10 cores so parallel agent builds leave headroom.
# This is a soft cap: JVM thread pools size to 6 cores. macOS has no hard per-process CPU limit.
# Revisit if builds get too slow or the machine core count changes.
export JAVA_TOOL_OPTIONS="-XX:ActiveProcessorCount=6"

# Java 21, as in most of our CI. Without this, macOS finds no Java and sbt takes Homebrew's newest. A project that
# needs another version sets its own JAVA_HOME, which stays. bashrc/init/java.bash does the same for agents.
if [[ -z ${JAVA_HOME-} && -d /opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home ]]; then
  export JAVA_HOME=/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home
fi
