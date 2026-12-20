PY ?= python3

dataset:            ## derive the variant recipes' timelines, compile timelines -> build/ + manifest
	$(PY) tools/derive.py
	$(PY) tools/compile.py

lint:               ## the checks before a compile: repo + timeline lints, the bound values' sources, the release map, and zero meas-pending among them (no writes; the canonical lints run inside the compile)
	$(PY) tools/lint.py --freeze

test:               ## invariant test suite
	$(PY) -m pytest tools/tests -q

check:              ## CI gate, after `dataset`: the derived timelines and the manifest equal to their committed bytes, build/ equal to the manifest
	$(PY) tools/derive.py --check
	$(PY) tools/check_build.py

.PHONY: dataset lint test check
