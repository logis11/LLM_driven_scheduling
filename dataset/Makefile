PY ?= python3

dataset:            ## derive variants + grid, compile timelines -> build/ + manifest
	$(PY) tools/derive.py
	$(PY) tools/compile.py

variants:           ## the RQ0 gate spec's sensitivity variants -> build/ + variants manifest (needs `dataset`)
	$(PY) tools/variants.py

generated:          ## the generated layer: the sets grids.yaml names, composed or renamed from the C1 task sets -> generated/ (not committed) + build/ + one manifest per set
	$(PY) tools/generate.py

tuning-set:         ## the driver table tuning set: 160 files, five per driver-table cell, from the C1 timelines and the C7 recipes under seeds of their own -> generated/tuning-set/ (not committed) + build/ + its manifest (12.4)
	$(PY) tools/tuning_set.py

lint:               ## the checks before a compile: repo + timeline lints, the bound values' sources, the grid definition, the release map, and zero meas-pending among them (no writes; the canonical lints run inside the compile)
	$(PY) tools/lint.py --freeze

test:               ## invariant test suite
	$(PY) -m pytest tools/tests -q

check:              ## CI gate, after `dataset variants generated tuning-set`: derived files, grid (all 32 cells), every manifest, derived timeline and the coverage grid equal to its committed bytes, build/ equal to the manifests' union
	$(PY) tools/derive.py --check --require-coverage
	$(PY) tools/check_build.py

.PHONY: dataset variants generated tuning-set lint test check
