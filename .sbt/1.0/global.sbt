// Stop an idle sbt server after 10 minutes instead of 7 days. A forgotten one keeps the threads of its last tests.
Global / serverIdleTimeout := Some(new scala.concurrent.duration.FiniteDuration(10, java.util.concurrent.TimeUnit.MINUTES))
