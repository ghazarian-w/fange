PREFIX ?= $(HOME)/.local

.PHONY: install install-copy uninstall check

install:
	./install.sh --prefix "$(PREFIX)" --link

install-copy:
	./install.sh --prefix "$(PREFIX)" --copy

uninstall:
	./install.sh --prefix "$(PREFIX)" --uninstall

check:
	@for f in bin/fange-* install.sh; do \
		case "$$(head -n 1 "$$f")" in \
			*python*) python3 -m py_compile "$$f" || exit 1 ;; \
			*) bash -n "$$f" || exit 1 ;; \
		esac; \
	done
	python3 -m py_compile lib/fange_tagio.py lib/fange_config.py
	python3 -m py_compile plugins/quodlibet/*.py || exit 1
	@echo "Syntax checks passed."
