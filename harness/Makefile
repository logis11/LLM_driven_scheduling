PY ?= python3

# The files of the dataset the suite runs to the end on the mock simulator (tools/tests/conftest.py): an application
# typed into, one driven by the pointer with a waited-for job, one that plays, a file with no application in front that
# holds a job that can be put off and one start of two entries, and the two levels of one situation. The last two
# are run by the mock simulator's own tests alone.
FILES = writer--alone gimp--export--alone mpv-video--alone \
        none--package-lists--upgrade-terminal+module-build-terminal--alone code--alone code--open \
        none--train-terminal--alone none--package-lists--alone

lint:               ## the example machine configuration, the runner's settings against the daemon's, the dataset's index, the boot defaults
	$(PY) tools/lint.py

files:              ## write the files the suite runs into dataset/build/shapes-single/, and fetch the catalogue the `catalogue` condition reads
	$(PY) ../dataset/tools/compile.py $(foreach f,$(FILES),--only '$(f)')
	$(MAKE) -C ../daemon catalogue

test-quick:         ## the suite without the tests that run files of the dataset to the end: the edit loop
	$(PY) -m pytest tools/tests -q -m "not slow"

test:               ## the whole suite; a test on a file that is not built is skipped (`make files`)
	$(PY) -m pytest tools/tests -q

.PHONY: lint files test-quick test
