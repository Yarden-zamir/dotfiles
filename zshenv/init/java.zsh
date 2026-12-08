# Cap every JVM (sbt, Gradle, test forks) at 6 of 10 cores so parallel agent builds leave headroom.
# This is a soft cap: JVM thread pools size to 6 cores. macOS has no hard per-process CPU limit.
# Revisit if builds get too slow or the machine core count changes.
export JAVA_TOOL_OPTIONS="-XX:ActiveProcessorCount=6"
