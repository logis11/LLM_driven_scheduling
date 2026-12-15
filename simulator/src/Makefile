# The reference simulator. `make` builds ./sim; `make version` prints the string the trace header
# carries in `sim`, which the runner's machine configuration names as the simulator's `version`
# (harness/runner.example.yaml). The version is the git blob hash of the source bytes, so it
# changes exactly when the source does — a stale binary names a stale version.
CXX      ?= g++
CXXFLAGS ?= -std=c++17 -O2 -g -Wall -Wextra
VERSION  := simulator@$(shell cat sim.cpp mini_json.hpp | git hash-object --stdin | cut -c1-12)

sim: sim.cpp mini_json.hpp
	$(CXX) $(CXXFLAGS) -DSIM_VERSION='"$(VERSION)"' -o $@ sim.cpp

version:
	@echo $(VERSION)

# the unit tests on this binary (black-box, a few seconds): demand across config switches
# (memo_261010 D2); then the RQ0 gate spec's conformance items no hand fixture shows
# (`simulator-conformance`; the integration gate's spec, _dev/docs/spec/jioh/task-10.2-integration-gate.md,
# decisions 4, 6 and 7) — the batch class's two and the cap's ceiling (d) are gone on branch
# exp/cfs-weights — the strict idle class (e), the frame chain in EDF's deadline class (f), the spawn-table wake and
# the children wait on the two reference workloads (i, g), the invocation contract's refusals (h);
# the channel-addressed WAKE (stage AG, 13.3 changelog D3); WAIT_UNTIL (stage AH, D14); a cycle: WAIT
# in B2's periodic class (stage AJ, 13.4); CFS's weights and the context-switch cost (exp/cfs-weights)
check: sim
	python3 ../tests/test_switch_demand.py ./sim
	python3 ../tests/test_idle_class.py ./sim
	python3 ../tests/test_edf_chain.py ./sim
	python3 ../tests/test_spawn_children.py ./sim
	python3 ../tests/test_invocation.py ./sim
	python3 ../tests/test_channel_wake.py ./sim
	python3 ../tests/test_wait_until.py ./sim
	python3 ../tests/test_cycle_class.py ./sim
	python3 ../tests/test_cfs_weights.py ./sim
	python3 ../tests/test_ctx_switch.py ./sim

# each behavioural test above fails on a simulator without its behaviour: a mutant of this source
# with the behaviour's line taken out (the integration gate's spec, decision 8)
mutants:
	python3 ../tests/mutants.py

.PHONY: version check mutants
