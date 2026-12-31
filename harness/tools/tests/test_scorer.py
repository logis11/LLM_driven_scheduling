"""The share of the harm removed and the comparison with the rules, on values written by hand (metrics doc §7)."""

import pytest

from conftest import front, record_of
from harness import index as idx
from harness import report, scorer

RECORD = record_of(front("ed", "keys"), [{"start": ["build"], "label": idx.WAITED},
                                         {"start": ["bak"], "label": idx.PUT_OFF}], file_id="ed--build--bak--alone")


def works(keys, build, bak, n=10):
    return {"app:ed": {"input_latency": {"n": n, "sum": keys, "censored": 0}},
            "job:build": {"start": 0, "end": build, "time": build}, "job:bak": {"start": 0, "end": bak, "time": bak}}


def one(condition, values, **more):
    return {"condition": condition, "setting": {}, "works": values, "applied": {"entries": 0, "ignored": 0}, **more}


def measures(**runs):
    base = {"linux_default": one("linux_default", works(1000, 500, 300)),
            "ground_truth": one("ground_truth", works(700, 450, 900)),
            # three settings of a rule: the editor does best at the first, the build at the second
            "combined_rule/front=-20,raised=0,lowered=0": one("combined_rule", works(400, 520, 310)),
            "combined_rule/front=0,raised=-20,lowered=idle": one("combined_rule", works(900, 420, 990)),
            "combined_rule/front=0,raised=0,lowered=0": {"condition": "combined_rule", "setting": {},
                                                         "same_as": "linux_default"},
            "llm_nice/asking=0/delay=measured": one("llm_nice", works(450, 430, 800), asking=0, delay="measured"),
            "llm_nice/asking=0/delay=0": one("llm_nice", works(400, 420, 800), asking=0, delay=0),
            "llm_nice/asking=1/delay=measured": one("llm_nice", works(1100, 500, 300), asking=1, delay="measured")}
    base.update(runs)
    return {"file": RECORD.id, "runs": base,
            "solo": {"app:ed": {"values": {"input_latency": {"n": 10, "sum": 200, "censored": 0}}},
                     "job:build": {"values": {"start": 0, "end": 400, "time": 400}}}}


def test_the_harm_the_amount_removed_and_the_share():
    ed = scorer.score(RECORD, measures())["works"]["app:ed"]
    assert (ed["default"], ed["solo"], ed["harm"]) == (1000, 200, 800)
    assert ed["conditions"]["ground_truth"] == {"value": 700, "removed": 300, "share": 300 / 800}
    run = ed["conditions"]["llm_nice"]["runs"]["asking=1/delay=measured"]
    assert (run["removed"], run["share"]) == (-100, -100 / 800)         # worse than the default: below zero, not cut
    build = scorer.score(RECORD, measures())["works"]["job:build"]
    assert build["conditions"]["combined_rule"]["share"] == 80 / 100
    assert build["conditions"]["llm_nice"]["runs"]["asking=0/delay=0"]["share"] == 80 / 100


def test_a_rule_s_value_is_that_of_the_setting_each_work_did_best_at():
    """Two works, two settings: the opponent's values need not come from one setting (14.11 spec, decision 10)."""
    s = scorer.score(RECORD, measures())["works"]
    assert s["app:ed"]["conditions"]["combined_rule"]["value"] == 400
    assert s["app:ed"]["conditions"]["combined_rule"]["setting"] == "front=-20,raised=0,lowered=0"
    assert s["job:build"]["conditions"]["combined_rule"]["value"] == 420
    assert s["job:build"]["conditions"]["combined_rule"]["setting"] == "front=0,raised=-20,lowered=idle"


def test_each_run_of_the_llm_is_set_against_each_other_condition_s_value():
    s = scorer.score(RECORD, measures())["works"]
    against = s["app:ed"]["conditions"]["llm_nice"]["runs"]["asking=0/delay=0"]["against"]
    assert against == {"linux_default": "better", "ground_truth": "better", "combined_rule": "equal"}
    against = s["job:build"]["conditions"]["llm_nice"]["runs"]["asking=0/delay=measured"]["against"]
    assert against == {"linux_default": "better", "ground_truth": "better", "combined_rule": "worse"}


def test_whether_one_setting_matches_the_llm_on_every_scored_work():
    found = scorer.score(RECORD, measures())["dominance"]
    # at the time taken the LLM has 450 and 430: no setting is as good on both. At zero it has 400 and 420: the two
    # settings each equal it on one work and are worse on the other. The second asking, 1100 and 500, is matched by the
    # setting that has 900 and 420 — the first found; the one that is the Linux default itself matches it too
    assert found["llm_nice/asking=0/delay=measured"] == {"combined_rule": None}
    assert found["llm_nice/asking=0/delay=0"] == {"combined_rule": None}
    assert found["llm_nice/asking=1/delay=measured"] == {"combined_rule": "front=0,raised=-20,lowered=idle"}


def test_a_work_not_scored_is_given_at_the_scored_works_best_settings_and_as_its_range():
    bak = scorer.score(RECORD, measures())["works"]["job:bak"]
    assert (bak["scored"], bak["solo"], bak["harm"]) == (False, None, None)
    rule = bak["conditions"]["combined_rule"]
    assert (rule["least"], rule["greatest"]) == (300, 990)
    assert rule["at_best_of"]["app:ed"] == {"value": 310, "setting": "front=-20,raised=0,lowered=0"}
    assert rule["at_best_of"]["job:build"] == {"value": 990, "setting": "front=0,raised=-20,lowered=idle"}
    assert bak["conditions"]["ground_truth"] == {"value": 900}
    assert "against" not in bak["conditions"]["llm_nice"]["runs"]["asking=0/delay=0"]


def test_no_share_is_formed_where_the_harm_is_exactly_zero():
    m = measures()
    m["solo"]["app:ed"]["values"]["input_latency"]["sum"] = 1000
    ed = scorer.score(RECORD, m)["works"]["app:ed"]
    assert ed["harm"] == 0 and ed["conditions"]["ground_truth"] == {"value": 700, "removed": 300, "share": None}


def test_runs_that_hold_other_observations_are_not_scored():
    m = measures(ground_truth=one("ground_truth", works(700, 450, 900, n=9)))
    with pytest.raises(scorer.ScoreError, match="observations under different runs"):
        scorer.score(RECORD, m)
    m = measures()
    del m["solo"]["job:build"]
    with pytest.raises(scorer.ScoreError, match="no solo run of job:build"):
        scorer.score(RECORD, m)


def test_a_shape_s_number_is_a_ratio_of_sums_within_one_kind_and_one_level():
    """14.11 spec, decision 14: the amounts removed summed over the situations, over the summed harm; a situation at the
    mean of its askings; the situations in which the harm is zero counted."""
    a = scorer.score(RECORD, measures())
    b = scorer.score(RECORD, measures(ground_truth=one("ground_truth", works(1000, 500, 300))))
    b["works"]["app:ed"].update(harm=0, solo=1000)
    b["works"]["app:ed"]["conditions"]["ground_truth"].update(removed=0, share=None)
    groups, better = report._groups([a, b], lambda s, key: [""])
    cell = {(g["kind"], g["condition"], g["delay"]): g for g in groups}
    truth = cell[idx.KEYSTROKE, "ground_truth", ""]
    assert (truth["situations"], truth["harm_zero"], truth["sum_harm"], truth["sum_removed"]) == (2, 1, 800, 300)
    assert truth["ratio"] == 300 / 800 and (truth["removed_min"], truth["removed_max"]) == (0, 300)
    llm = cell[idx.KEYSTROKE, "llm_nice", "measured"]               # two askings, 550 and -100: the situation's mean
    assert llm["sum_removed"] == 2 * (550 - 100) / 2
    assert {g["kind"] for g in groups} == {idx.KEYSTROKE, idx.JOB}  # the job that can be put off is in no sum
    tally = {(t["kind"], t["delay"], t["against"]): t for t in better if t["condition"] == "llm_nice"}
    assert tally[idx.KEYSTROKE, "measured", "combined_rule"]["runs"] == 4
    assert (tally[idx.JOB, "0", "combined_rule"]["equal"], tally[idx.JOB, "0", "combined_rule"]["runs"]) == (2, 2)
