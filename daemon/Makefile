PY ?= python3
# The string the runner's machine configuration names as the daemon's `version`: the git blob hash of
# the source bytes the daemon runs — daemon.py, the modules it imports and the name list — so it
# changes exactly when they do (the integration gate's spec, decision 10,
# _dev/docs/spec/jioh/task-10.2-integration-gate.md)
SOURCES := daemon.py $(sort $(wildcard tools/conditions/*.py)) rules/names.yaml
VERSION := daemon@$(shell cat $(SOURCES) | git hash-object --stdin | cut -c1-12)

test:               ## the daemon's contract tests (no network: the LLM condition runs from a stub)
	$(PY) -m pytest tools/tests -q

version:            ## the daemon's version string, daemon@<12 hex>
	@echo $(VERSION)

# The CachyOS catalogue the `catalogue` condition reads (docs/references.md, `ananicy-rules`): the
# commit the references pin, fetched into catalogue/ananicy-rules/, which is not committed. The
# checkout is held to the commit; `--catalogue` takes the directory.
CATALOGUE_REPO   := https://github.com/CachyOS/ananicy-rules
CATALOGUE_COMMIT := 03ef03fbf7e834385377432ccecaedd32e3414bb
catalogue:          ## fetch the CachyOS catalogue at its pinned commit into catalogue/ananicy-rules/
	@test -d catalogue/ananicy-rules/.git || git clone -q $(CATALOGUE_REPO) catalogue/ananicy-rules
	@git -C catalogue/ananicy-rules checkout -q --detach $(CATALOGUE_COMMIT)
	@test "$$(git -C catalogue/ananicy-rules rev-parse HEAD)" = "$(CATALOGUE_COMMIT)"
	@test -z "$$(git -C catalogue/ananicy-rules status --porcelain)" || { echo "catalogue/ananicy-rules is changed from the commit" >&2; exit 1; }
	@echo catalogue/ananicy-rules at $(CATALOGUE_COMMIT)

.PHONY: test version catalogue
