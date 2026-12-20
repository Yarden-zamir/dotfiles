STOW_DIR := $(abspath $(CURDIR)/..)
STOW_TARGET := $(HOME)
STOW_PACKAGE := $(notdir $(CURDIR))
# Private overlays are sibling containers: <parent>/dotfiles-*/main.
OVERLAY_HOMES := $(wildcard $(abspath $(CURDIR)/../..)/dotfiles-*/main/home)
STOW_FLAGS := --verbose --no-folding $(STOW_EXTRA)

.PHONY: stow stow-dry-run stow-adopt stow-adopt-dry-run sync check

stow-adopt stow-adopt-dry-run: STOW_FLAGS += --adopt
stow-dry-run stow-adopt-dry-run: STOW_FLAGS += --simulate
stow stow-dry-run stow-adopt stow-adopt-dry-run:
	stow $(STOW_FLAGS) --dir "$(STOW_DIR)" --target "$(STOW_TARGET)" "$(STOW_PACKAGE)"
	@for home in $(OVERLAY_HOMES); do \
		stow $(STOW_FLAGS) --dir "$$(dirname "$$home")" --target "$(STOW_TARGET)" home || exit 1; \
	done

sync:
	./bin/sync-secrets
	./bin/sync-agents

check: stow-dry-run
	./tests/agent-config.py
