# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 JMarcosHP
PREFIX ?= /usr
LIBEXECDIR ?= $(PREFIX)/libexec
DATADIR ?= $(PREFIX)/share
SYSCONFDIR ?= /etc
ACTIONS_DIR ?= $(DATADIR)/dnf5/libdnf.plugins.conf.d/actions.d
DESTDIR ?=
INSTALL ?= install

.PHONY: all check install

all:
	@:

check:
	bash -n src/snapper-hook
	python3 -c "compile(open('src/snapper-collector').read(), 'src/snapper-collector', 'exec')"
	@if command -v shellcheck >/dev/null 2>&1; then shellcheck src/snapper-hook; else echo "shellcheck not installed; skipping"; fi

install:
	$(INSTALL) -d "$(DESTDIR)$(LIBEXECDIR)/snapper-plugin-dnf5"
	$(INSTALL) -m 0755 src/snapper-hook "$(DESTDIR)$(LIBEXECDIR)/snapper-plugin-dnf5/snapper-hook"
	$(INSTALL) -m 0755 src/snapper-collector "$(DESTDIR)$(LIBEXECDIR)/snapper-plugin-dnf5/snapper-collector"
	$(INSTALL) -d "$(DESTDIR)$(ACTIONS_DIR)"
	sed -e 's|@COLLECTOR@|$(LIBEXECDIR)/snapper-plugin-dnf5/snapper-collector|g' -e 's|@HOOK@|$(LIBEXECDIR)/snapper-plugin-dnf5/snapper-hook|g' data/snapper.actions.in > "$(DESTDIR)$(ACTIONS_DIR)/snapper.actions"
	chmod 0644 "$(DESTDIR)$(ACTIONS_DIR)/snapper.actions"
	$(INSTALL) -d "$(DESTDIR)$(SYSCONFDIR)"
	if [ ! -e "$(DESTDIR)$(SYSCONFDIR)/snapper-plugin-dnf5.conf" ]; then \
		$(INSTALL) -m 0644 data/snapper-plugin-dnf5.conf "$(DESTDIR)$(SYSCONFDIR)/snapper-plugin-dnf5.conf"; \
	fi
