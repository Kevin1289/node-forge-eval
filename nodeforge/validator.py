"""Static node-graph validator — the deterministic core.

Catches exactly the structural mistakes LLMs make wiring node graphs, checked
against the real Blender node catalog:

- unknown-node-type / duplicate-node-id
- invalid-node-ref     (a link points at a node that doesn't exist)
- invented-socket      (a socket name that doesn't exist on that node type)
- type-mismatch        (incompatible data types, respecting Blender's implicit
                        scalar↔vector conversions; Geometry/String are strict)
- cycle                (a feedback loop)
- disconnected-output  (a Group Output input left unconnected)
"""
from __future__ import annotations

from .catalog import load_catalog

_SCALAR = {"Float", "Int", "Bool"}
_VEC = {"Vector", "Color"}


def _compatible(a: str, b: str) -> bool:
    if a == b:
        return True
    if a in _SCALAR and b in _SCALAR:
        return True
    if a in _VEC and b in _VEC:
        return True
    if (a in _SCALAR and b in _VEC) or (a in _VEC and b in _SCALAR):
        return True
    return False  # Geometry / String are strict


def _cycles(links, nodes) -> list[dict]:
    adj: dict[str, list[str]] = {n: [] for n in nodes}
    for link in links:
        fn, tn = link["from"][0], link["to"][0]
        if fn in adj and tn in adj:
            adj[fn].append(tn)
    WHITE, GREY, BLACK = 0, 1, 2
    color = {n: WHITE for n in nodes}

    def dfs(u):
        color[u] = GREY
        for v in adj[u]:
            if color[v] == GREY:
                return True
            if color[v] == WHITE and dfs(v):
                return True
        color[u] = BLACK
        return False

    for n in nodes:
        if color[n] == WHITE and dfs(n):
            return [{"type": "cycle", "detail": "the graph contains a feedback cycle"}]
    return []


def _disconnected_output(links, nodes, cat) -> list[dict]:
    connected_inputs = {(link["to"][0], link["to"][1]) for link in links}
    issues = []
    for nid, n in nodes.items():
        if n["type"] == "GroupOutput":
            for sock in cat.get("GroupOutput", {}).get("inputs", {}):
                if (nid, sock) not in connected_inputs:
                    issues.append({"type": "disconnected-output", "node": nid, "socket": sock,
                                   "detail": f"Group Output '{sock}' is not connected"})
    return issues


def validate(graph: dict, catalog: dict | None = None) -> list[dict]:
    cat = (catalog or load_catalog())["nodes"]
    issues: list[dict] = []
    nodes: dict[str, dict] = {}

    for n in graph.get("nodes", []):
        if n["id"] in nodes:
            issues.append({"type": "duplicate-node-id", "detail": n["id"]})
        nodes[n["id"]] = n
        if n["type"] not in cat:
            issues.append({"type": "unknown-node-type", "node": n["id"], "detail": n["type"]})

    for li, link in enumerate(graph.get("links", [])):
        fn, fs = link["from"]
        tn, ts = link["to"]
        if fn not in nodes or tn not in nodes:
            issues.append({"type": "invalid-node-ref", "link": li,
                           "detail": fn if fn not in nodes else tn})
            continue
        fdef = cat.get(nodes[fn]["type"], {})
        tdef = cat.get(nodes[tn]["type"], {})
        outs, ins = fdef.get("outputs", {}), tdef.get("inputs", {})
        if fs not in outs:
            issues.append({"type": "invented-socket", "node": fn, "socket": fs, "link": li,
                           "detail": f"{nodes[fn]['type']} has no output '{fs}'"})
            continue
        if ts not in ins:
            issues.append({"type": "invented-socket", "node": tn, "socket": ts, "link": li,
                           "detail": f"{nodes[tn]['type']} has no input '{ts}'"})
            continue
        if not _compatible(outs[fs], ins[ts]):
            issues.append({"type": "type-mismatch", "link": li,
                           "detail": f"{outs[fs]} → {ins[ts]} ({fn}.{fs} → {tn}.{ts})"})

    issues += _cycles(graph.get("links", []), nodes)
    issues += _disconnected_output(graph.get("links", []), nodes, cat)
    return issues
