"""The corner sets of the variant builder (9.14 decision 10; 13.3 spec, decision 18): a carried value on an entry
still compiled from tables scales its table in the library copy; one on an entry that replays its recorded threads
scales the threads it names in the replayed stream, an item of the entry's `threads.scale`."""

import pytest
import yaml

from wlc.variants import VariantError, load_spec, scaled_library


@pytest.fixture
def lib_doc(repo_root):
    return yaml.safe_load((repo_root / "dataset" / "archetypes.yaml").read_text())


def test_a_replayed_entrys_values_scale_its_named_threads_and_a_table_entrys_its_tables(repo_root, lib_doc):
    spec = load_spec(repo_root / "dataset" / "variants.yaml")
    low = scaled_library(lib_doc, spec["carried_values"], "low")
    editor = low["archetypes"]["code-editor"]["params"]
    assert editor["threads"]["scale"] == [
        {"process": "utility:node.mojom.NodeService", "comm": "libuv-worker", "gaps": 0.9437},
        {"process": "utility:node.mojom.NodeService", "comm": "libuv-worker", "runs": 0.9764}]
    assert editor["components"] == lib_doc["archetypes"]["code-editor"]["params"]["components"]   # not compiled
    steam = low["archetypes"]["game-client"]["params"]["threads"]["scale"]
    assert {(s["comm"], s["runs"]) for s in steam} == {("steamwebhelper", 0.947), ("steam", 0.899),
                                                       ("IPC:CSteamEngin", 0.912), ("VizCompositorTh", 0.944)}
    # cpu-batch replays its kdenlive_render binding; its python3 binding's values stay on its tables
    batch = low["archetypes"]["cpu-batch"]["params"]
    assert "scale" not in batch["threads"]
    assert batch["python3_run"] != lib_doc["archetypes"]["cpu-batch"]["params"]["python3_run"]
    assert "scale" not in lib_doc["archetypes"]["code-editor"]["params"]["threads"]   # a copy


def test_a_replayed_entrys_value_that_names_no_threads_is_refused(lib_doc):
    value = {"entry": "code-editor", "component": "utility/libuv-worker", "table": "gap", "half_width": 0.05}
    with pytest.raises(VariantError, match="decision 18"):
        scaled_library(lib_doc, [value], "high")
    with pytest.raises(VariantError, match="decision 18"):
        scaled_library(lib_doc, [{**value, "threads": {"comm": "libuv-worker"}, "table": "block"}], "high")
