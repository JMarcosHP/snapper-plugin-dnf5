# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 JMarcosHP
PREFIX ?= /usr
BINDIR ?= $(PREFIX)/bin
LIBEXECDIR ?= $(PREFIX)/libexec
DATADIR ?= $(PREFIX)/share
SYSCONFDIR ?= /etc
ACTIONS_DIR ?= $(DATADIR)/dnf5/libdnf.plugins.conf.d/actions.d
CONFIG_DIR ?= $(DATADIR)/snapper-plugin-dnf5
PYTHON3 ?= /usr/bin/python3
DESTDIR ?=
INSTALL ?= install
BUILDDIR ?= build

ACTION = $(BUILDDIR)/snapper-dnf5-action
ACTIONS = $(BUILDDIR)/snapper.actions

.PHONY: all check install uninstall clean

all: $(ACTION) $(ACTIONS)

# Build-time paths avoid PATH differences in PackageKit and dnf5daemon.
$(ACTION): src/snapper-dnf5-action.in Makefile
	mkdir -p $(BUILDDIR)
	sed -e '1s|^#!.*|#!$(PYTHON3)|' \
	    -e 's|^SNAPPER_BIN = .*|SNAPPER_BIN = "$(BINDIR)/snapper"|' \
	    -e 's|^DEFAULT_CONFIG = .*|DEFAULT_CONFIG = "$(CONFIG_DIR)/dnf5-action.conf"|' \
	    -e 's|^OVERRIDE_CONFIG = .*|OVERRIDE_CONFIG = "$(SYSCONFDIR)/snapper-plugin-dnf5.conf"|' $< > $@
	chmod 0755 $@

$(ACTIONS): data/snapper.actions.in Makefile
	mkdir -p $(BUILDDIR)
	sed -e 's|@ACTION@|$(LIBEXECDIR)/snapper-plugin-dnf5/snapper-dnf5-action|g' $< > $@

check: all
	SNAPPER_DNF5_ACTION="$(abspath $(ACTION))" python3 tests/test-action.py

install: all
	$(INSTALL) -d "$(DESTDIR)$(LIBEXECDIR)/snapper-plugin-dnf5"
	$(INSTALL) -m 0755 $(ACTION) "$(DESTDIR)$(LIBEXECDIR)/snapper-plugin-dnf5/snapper-dnf5-action"
	$(INSTALL) -d "$(DESTDIR)$(ACTIONS_DIR)"
	$(INSTALL) -m 0644 $(ACTIONS) "$(DESTDIR)$(ACTIONS_DIR)/snapper.actions"
	$(INSTALL) -d "$(DESTDIR)$(CONFIG_DIR)"
	$(INSTALL) -m 0644 data/dnf5-action.conf "$(DESTDIR)$(CONFIG_DIR)/dnf5-action.conf"
	$(INSTALL) -d "$(DESTDIR)$(SYSCONFDIR)"
	if [ ! -e "$(DESTDIR)$(SYSCONFDIR)/snapper-plugin-dnf5.conf" ]; then \
		$(INSTALL) -m 0644 data/snapper-plugin-dnf5.conf "$(DESTDIR)$(SYSCONFDIR)/snapper-plugin-dnf5.conf"; \
	fi

uninstall:
	rm -f "$(DESTDIR)$(LIBEXECDIR)/snapper-plugin-dnf5/snapper-dnf5-action"
	rm -f "$(DESTDIR)$(ACTIONS_DIR)/snapper.actions"
	rm -f "$(DESTDIR)$(CONFIG_DIR)/dnf5-action.conf"
	rm -f "$(DESTDIR)$(SYSCONFDIR)/snapper-plugin-dnf5.conf"

clean:
	rm -rf $(BUILDDIR)
