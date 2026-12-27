"""Which files change beyond the library's hash, and which demands move (beyond_hash.py)."""
import beyond_hash


def test_a_value_moves_when_it_differs_from_head_s_or_one_side_lacks_it():
    assert beyond_hash.moved({"a": 1.0, "b": 2.0, "d": 4.0}, {"a": 1.0, "b": 2.5, "c": 3.0}) == \
        {"b": (2.0, 2.5), "c": (None, 3.0), "d": (4.0, None)}
