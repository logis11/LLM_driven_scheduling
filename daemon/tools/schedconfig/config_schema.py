"""Machine-readable copy of the `cpu_scheduler` config schema as branch `exp/cfs-weights` changes it.

On this branch the behavioural batch class is gone, and with it `batch_bandwidth_cap` and LOTTERY
(whose tickets were split by that class). CFS is added, after Linux's completely fair scheduler:
each task carries a weight on the cgroup v2 `cpu.weight` scale (1–10000, 100 the default, nice 0),
keyed by the name a recognizer sees, and the lane is shared in proportion to the weights. The
recognizer no longer picks an algorithm or a driver-table row. It states how much each running
process matters, as a number, and only the weights change from one schedule entry to the next.

The simulator (`simulator/src/sim.cpp`, its schedule loader) and the boot-default schema
(`harness/boot-defaults/schema/boot-default.schema.json`) hold the same ranges; a test pins the boot
defaults to `schema_default`.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    json_type: str      # "integer" | "number"
    lo: float
    hi: float
    default: float

    def check(self, value):
        """Returns a violation string, or None."""
        if isinstance(value, bool):
            return "must be a number"
        if self.json_type == "integer":
            if not isinstance(value, int):
                return "must be an integer"
        elif not isinstance(value, (int, float)):
            return "must be a number"
        if not self.lo <= value <= self.hi:
            return f"{value} outside [{self.lo:g}, {self.hi:g}]"
        return None


ALGORITHMS = {
    "CFS": {   # Linux's sysctl defaults at one CPU
        "sched_latency_us":      Field("integer", 1000, 100000, 6000),
        "min_granularity_us":    Field("integer", 100, 10000, 750),
        "wakeup_granularity_us": Field("integer", 0, 50000, 1000),
    },
    "MLFQ": {
        "num_queues":        Field("integer", 2, 8, 3),
        "timeslice_us":      Field("integer", 500, 100000, 10000),
        "timeslice_growth":  Field("number", 1, 8, 2),
        "boost_interval_us": Field("integer", 10000, 10000000, 100000),
    },
    "EDF": {
        "residual_timeslice_us": Field("integer", 500, 100000, 10000),
    },
    "FIFO": {},
}

WEIGHT_RANGE = (1, 10000)    # cgroup v2 cpu.weight
WEIGHT_DEFAULT = 100         # a name the config does not list weighs this (nice 0)

# Linux's sched_prio_to_weight (kernel/sched/core.c), nice -20 … 19, nice 0 = 1024
NICE_TO_WEIGHT = (
    88761, 71755, 56483, 46273, 36291, 29154, 23254, 18705, 14949, 11916,
    9548, 7620, 6100, 4904, 3906, 3121, 2501, 1991, 1586, 1277,
    1024, 820, 655, 526, 423, 335, 272, 215, 172, 137,
    110, 87, 70, 56, 45, 36, 29, 23, 18, 15,
)


def nice_to_cpu_weight(nice):
    """A nice value on the cpu.weight scale, as cgroup v2 converts it (weight · 100 / 1024, at
    least 1): nice 0 → 100, nice -20 → 8668, nice 19 → 1."""
    if not -20 <= nice <= 19:
        raise ValueError(f"nice {nice} outside [-20, 19]")
    return max(1, NICE_TO_WEIGHT[nice + 20] * 100 // 1024)


def schema_default(algorithm):
    """The default params for an algorithm — the boot default's."""
    return {name: spec.default for name, spec in ALGORITHMS[algorithm].items()}


def check_params(algorithm, params):
    """Exactly the declared fields, in range. Returns a list of violation strings."""
    fields = ALGORITHMS[algorithm]
    errors = []
    for name in fields:
        if name not in params:
            errors.append(f"{algorithm} params: missing {name!r}")
    for name in params:
        if name not in fields:
            errors.append(f"{algorithm} params: unexpected {name!r}")
    for name, spec in fields.items():
        if name in params:
            problem = spec.check(params[name])
            if problem:
                errors.append(f"{algorithm} params.{name} {problem}")
    return errors


def check_weights(algorithm, weights):
    """Weights are CFS's alone: a name → an integer in WEIGHT_RANGE. Returns violation strings."""
    if weights is None:
        return []
    if algorithm != "CFS":
        return [f"weights belong to CFS, not {algorithm}"]
    if not isinstance(weights, dict):
        return ["weights must be an object of name → weight"]
    errors = []
    for name, w in weights.items():
        if isinstance(w, bool) or not isinstance(w, int) or not WEIGHT_RANGE[0] <= w <= WEIGHT_RANGE[1]:
            errors.append(f"weight of {name!r} is {w!r}, not an integer in [{WEIGHT_RANGE[0]}, {WEIGHT_RANGE[1]}]")
    return errors
