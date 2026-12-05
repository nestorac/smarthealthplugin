# Makefile for smarthealthplugin

PREFIX ?= /usr
DATADIR ?= $(PREFIX)/share
POLKITDIR ?= $(DATADIR)/polkit-1/actions

.PHONY: install-policy uninstall-policy

install-policy:
	install -d $(DESTDIR)$(POLKITDIR)
	install -m 644 data/org.smarthealthplugin.smartctl.policy $(DESTDIR)$(POLKITDIR)/

uninstall-policy:
	rm -f $(DESTDIR)$(POLKITDIR)/org.smarthealthplugin.smartctl.policy

# Convenience target
install: install-policy

uninstall: uninstall-policy
