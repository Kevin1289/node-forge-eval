"""Generate a wrong candidate by corrupting a correct graph (the "corruption gallery").

Each op reproduces a documented LLM node-wiring mistake:
  invent_socket  -> rename a link's target socket to a bogus name
  type_mismatch  -> repoint a link to a real-but-incompatible socket
  cycle          -> add a link that closes a feedback loop
  disconnect     -> drop a link (leaves an output disconnected)
"""
from __future__ import annotations

import copy


def apply(graph: dict, perturb: dict | None) -> dict:
    if not perturb:
        return copy.deepcopy(graph)
    g = copy.deepcopy(graph)
    links = g.setdefault("links", [])
    t = perturb["type"]
    if t == "invent_socket":
        tn, ts = links[perturb["link"]]["to"]
        links[perturb["link"]]["to"] = [tn, ts + "_typo"]
    elif t == "type_mismatch":
        tn, _ = links[perturb["link"]]["to"]
        links[perturb["link"]]["to"] = [tn, perturb["to_socket"]]
    elif t == "cycle":
        links.append({"from": perturb["from"], "to": perturb["to"]})
    elif t == "disconnect":
        del links[perturb["link"]]
    else:
        raise ValueError(f"unknown perturbation '{t}'")
    return g
