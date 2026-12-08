STOW_DIR := $(abspath $(CURDIR)/..)
STOW_TARGET := $(HOME)
STOW_PACKAGE := $(notdir $(CURDIR))
# Private overlays keep files for $HOME in a `home/` folder: ~/Github/dotfiles-<name>/main/home.
OVERLAY_HOMES := $(wildcard $(HOME)/Github/dotfiles-*/main/home)

.PHONY: stow-adopt stow-adopt-dry-run sync check

stow-adopt:
	stow --verbose --dir "$(STOW_DIR)" --target "$(STOW_TARGET)" "$(STOW_PACKAGE)" --adopt
	@for home in $(OVERLAY_HOMES); do \
		stow --verbose --dir "$$(dirname "$$home")" --target "$(STOW_TARGET)" home --adopt || exit 1; \
	done

stow-adopt-dry-run:
	stow --verbose --simulate --dir "$(STOW_DIR)" --target "$(STOW_TARGET)" "$(STOW_PACKAGE)" --adopt
	@for home in $(OVERLAY_HOMES); do \
		stow --verbose --simulate --dir "$$(dirname "$$home")" --target "$(STOW_TARGET)" home --adopt || exit 1; \
	done

sync:
	./bin/sync-secrets
	./bin/sync-agents

check: stow-adopt-dry-run
	./tests/agent-config.py
