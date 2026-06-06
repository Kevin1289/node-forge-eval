"""Validator unit tests + the offline invariant (valid passes, corruptions fail)."""
from __future__ import annotations

import pytest

from nodeforge import loader, runner
from nodeforge.validator import validate

CAT = {"nodes": {
    "A": {"inputs": {}, "outputs": {"Geo": "Geometry", "Num": "Float"}},
    "B": {"inputs": {"Geo": "Geometry", "Val": "Float", "Vec": "Vector"}, "outputs": {"Geo": "Geometry"}},
    "GroupOutput": {"inputs": {"Geometry": "Geometry"}, "outputs": {}},
}}


def _g(links):
    return {"nodes": [{"id": "a", "type": "A"}, {"id": "b", "type": "B"},
                      {"id": "o", "type": "GroupOutput"}],
            "links": links}


def test_valid_graph_has_no_issues():
    g = _g([{"from": ["a", "Geo"], "to": ["b", "Geo"]}, {"from": ["b", "Geo"], "to": ["o", "Geometry"]}])
    assert validate(g, CAT) == []


def test_invented_socket():
    g = _g([{"from": ["a", "Geo"], "to": ["b", "Nope"]}, {"from": ["b", "Geo"], "to": ["o", "Geometry"]}])
    assert any(i["type"] == "invented-socket" for i in validate(g, CAT))


def test_type_mismatch():
    g = _g([{"from": ["a", "Geo"], "to": ["b", "Val"]}, {"from": ["b", "Geo"], "to": ["o", "Geometry"]}])
    assert any(i["type"] == "type-mismatch" for i in validate(g, CAT))


def test_scalar_vector_conversion_is_allowed():
    g = _g([{"from": ["a", "Num"], "to": ["b", "Vec"]}, {"from": ["a", "Geo"], "to": ["b", "Geo"]},
            {"from": ["b", "Geo"], "to": ["o", "Geometry"]}])
    assert [i for i in validate(g, CAT) if i["type"] == "type-mismatch"] == []


def test_cycle():
    g = _g([{"from": ["b", "Geo"], "to": ["b", "Geo"]}, {"from": ["b", "Geo"], "to": ["o", "Geometry"]}])
    assert any(i["type"] == "cycle" for i in validate(g, CAT))


def test_disconnected_output():
    g = _g([{"from": ["a", "Geo"], "to": ["b", "Geo"]}])
    assert any(i["type"] == "disconnected-output" for i in validate(g, CAT))


@pytest.mark.parametrize("task,cand",
                         [(t, c) for t, cands in loader.load_all() for c in cands],
                         ids=lambda x: getattr(x, "id", getattr(x, "name", "")))
def test_offline_invariant(task, cand):
    v = runner.run_offline(task, cand)
    if cand.label == "correct":
        assert v.passed, f"{task.id}/{cand.name} should be valid: {v.detail}"
    elif cand.label == "wrong":
        assert not v.passed, f"{task.id}/{cand.name} should be caught"
