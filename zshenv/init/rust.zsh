# Share compiled Rust crates between checkouts. bashrc/init/rust.bash does the same for coding agents.
# ALLOW_INCREMENTAL: Cargo's incremental builds pass through uncached instead of failing.
# IGNORE_SERVER_IO_ERROR: a sandbox without network compiles without the cache instead of failing.
if [[ -z ${RUSTC_WRAPPER-} && -x /opt/homebrew/bin/sccache ]]; then
  export RUSTC_WRAPPER=/opt/homebrew/bin/sccache SCCACHE_ALLOW_INCREMENTAL=1 SCCACHE_IGNORE_SERVER_IO_ERROR=1
fi
