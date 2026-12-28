# Share compiled Rust crates between checkouts, as zshenv/init/rust.zsh does for zsh and explains.
if [[ -z ${RUSTC_WRAPPER-} && -x /opt/homebrew/bin/sccache ]]; then
  export RUSTC_WRAPPER=/opt/homebrew/bin/sccache SCCACHE_ALLOW_INCREMENTAL=1 SCCACHE_IGNORE_SERVER_IO_ERROR=1
fi
