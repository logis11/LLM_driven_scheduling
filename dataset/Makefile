PY ?= python3
SAMPLE ?= 40
JOBS ?= 5

dataset:            ## compose and compile every file the rule gives (some two hours), and write the manifest; no file is kept
	$(PY) tools/compile.py --jobs $(JOBS)

desktop:            ## fold the desktop record into desktop.yaml, from desktop-map.yaml and the records of sub-task 14.5
	$(PY) tools/desktop_fold_in.py

lint:               ## the checks before a build: the repo lints, the values the files bind and their sources, the composition rule, the release map, and zero meas-pending among them (no writes; the canonical lints run inside the build)
	$(PY) tools/lint.py --freeze

test:               ## invariant test suite
	$(PY) -m pytest tools/tests -q

check:              ## desktop.yaml and the manifest equal to their committed bytes, the manifest's inputs the working tree's, every file kept in build/ the one it pins
	$(PY) tools/desktop_fold_in.py --check
	$(PY) tools/check_build.py

check-files:        ## SAMPLE files (default 40) drawn by the inputs' hash compiled again and held against the manifest; SAMPLE= for all
	$(PY) tools/compile.py --check --jobs $(JOBS) $(if $(SAMPLE),--sample $(SAMPLE))

files:              ## write the files ONLY names, an id or a pattern over them, into build/shapes-single/: make files ONLY='gimp--*--alone'
	$(PY) tools/compile.py --only '$(ONLY)'

.PHONY: dataset desktop lint test check check-files files
