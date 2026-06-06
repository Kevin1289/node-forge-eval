# Plan: `node-forge-eval` — 2D & 3D Digital Media (Blender / Geometry Nodes)

> Status: PLANNED. Sibling to `geo-eval-forge` (reference implementation). Spec only; no code yet.

## Goal (one sentence)

A **golden benchmark for the one thing LLMs provably can't do in 3D — wire a node graph**: every socket is real, every link type-checks, semantically-wrong-but-valid graphs are caught by a deterministic render diff, and the wrong answers are labeled — surfaced in an interactive node-graph explorer.

## Why this project (pain + where AI fails + demand)

Node-based tools (Geometry Nodes, shader graphs) and 3D topology require spatial + graph reasoning that text-only models fail at.

- **bpy + Geometry Nodes break across nearly every Blender release** (fields rewrite in 3.0 invalidated essentially every prior tutorial; 4.x→5.0 renames). No code older than one release is trustworthy.
- **AI hallucinates invalid bpy code, node sockets, and links** — inventing sockets that don't exist, plugging Color into Vector, guessing nested property paths. (BlenderArtists "ChatGPT + Blender is MADNESS"; the Blender-MCP ecosystem exists *because* text-to-script is unreliable.)
- **LLMs can't reason about node-graph topology from text** — GPT-4 can't even detect a cycle in a text-described graph; studies show models *read* graphs ~90% but *generate* valid ones far worse. AI meshes are non-manifold / self-intersecting and break UV/rigging downstream.

**Where AI fails:** generating a valid graph — correct socket existence, type-compatible links, no cycles/dangling inputs — and producing output that is *semantically* right, not just syntactically loadable.

**Demand:** frontier-lab marketplaces pay $50–200/hr for expert 3D demonstration data; **Moonlake AI** is explicitly building a Blender-in-the-loop agent that "learns from expert demonstrations" and hiring people to build benchmarks for whether agents can "construct, debug, and verify" 3D assets — a near-exact match.

## Design principle

**Proven, not asserted.** A **static validator** parses any candidate node tree and checks socket existence against the *real* node definitions, type compatibility (rejects Color→Vector), link topology, and cycles/dangling inputs. A **deterministic render-diff** (pixel + perceptual, fixed seed/sample/colormanagement) catches graphs that are syntactically valid but render wrong. A **corruption gallery** ships hand-made broken variants per gold graph, each labeled with its failure class.

## Repository layout (target)

```
node-forge-eval/
├── README.md  LICENSE (MIT)  LICENSE-DATA (CC BY 4.0)  SECURITY.md  CONTRIBUTING.md
├── Makefile  pyproject.toml  docker-compose.yml  .dockerignore  .gitignore
├── infra/blender/Dockerfile            # pinned Blender (current LTS), headless
├── schema/{task.schema.json, graph.schema.json}   # machine-readable node-graph schema
├── nodeforge/                          # harness (Python)
│   ├── models.py loader.py runner.py score.py export.py cli.py
│   ├── bpy_export.py                   # introspect node defs + export graph schema/render (runs in Blender)
│   └── verifiers/{socket_exists, type_compat, topology_acyclic, render_diff}.py
├── tasks/<id>/{task.json, golden/{graph.json,render.png,rationale.md}, corruption/}
├── results/results.json
├── tests/{test_schema,test_validator,test_render_diff}.py
├── dashboard/                          # Next.js + React Flow node-graph explorer
└── .github/workflows/{ci.yml, pages.yml}
```

## Tasks (gold node graphs + labeled corruptions)

Each entry: a hand-built Geometry-Nodes/shader tree (field paradigm; repeat zones / closures where the LTS supports them) with a precise NL spec, a step-by-step wiring rationale, a headless render, and a machine-readable graph schema (nodes/sockets/dtypes/links). Examples:

1. **scatter-on-surface** (Geometry Nodes: Distribute Points on Faces → Instance on Points). Corruptions: invented socket, Color→Vector link, dangling Geometry input.
2. **parametric array + bevel** — repeat zone. Corruption: cycle introduced in the zone.
3. **procedural brick shader** — Voronoi/wave → BSDF. Corruption: type-mismatched link that loads but renders flat/wrong (caught by render-diff, not the validator).
4. **displacement via attribute** — capture/transfer attribute. Corruption: wrong attribute domain.

The **corruption gallery** = for each gold graph, ≥3 broken variants labeled `invented-socket | type-mismatch | cycle | dangling-input | semantic-wrong`.

## The 🌟 UI/UX showcase

Static dashboard (Next.js):

- **Interactive node-graph explorer** (React Flow) — render each gold graph as a node diagram; click a node to inspect sockets/types.
- **Render gallery** — the headless render beside each graph.
- **Corruption explorer** — flip through broken variants; the offending socket/link/cycle is highlighted on the graph with the validator's verdict.
- **Scorecard** + measured judge agreement.

## Toolchain notes

- Pinned **Blender LTS** Docker image, run headless (`blender --background --python`); `bpy_export.py` introspects real node-type definitions (socket names + dtypes) to drive the validator and exports per-graph schema JSON + a deterministic render PNG.
- Validator runs **without Blender** on the exported schema JSON (pure Python) → unit-testable; render-diff needs Blender (integration, marked).
- Golden schema JSON + render PNGs committed so dashboard + validator run offline.

## First milestone

Pinned Blender image + `bpy_export` + 6 gold graphs (with rationale + render) + corruption gallery + the 4 verifiers + offline/live runners + CLI + pytest + React Flow dashboard + CI. Prove in-session: the static validator catches invented sockets/type-mismatch/cycles on exported schemas, and a headless render-diff flags a semantically-wrong-but-valid graph.

## AI tier

🟢 — **no AI needed to build.** Validator + render-diff are deterministic; an optional model-eval add-on can grade a model-generated `.blend`/graph JSON against gold.

## Out of scope (→ roadmap)

The clean-topology / retopology demonstration set (`clean-topo-codex`); the GIMP/Inkscape/Krita 2D scripting kit (`polyglot-2d-traps`); the bpy version-drift Rosetta (`bpy-rosetta`).

## Verification (end-to-end)

```
make up
make run          # validate + render-diff all graphs & corruptions -> results.json
make test         # pytest: socket/type/cycle checks on schemas, render-diff oracle
make export       # dataset/{records,preference_pairs}.jsonl
make dashboard    # static site: React Flow explorer + render gallery + corruption explorer
```
Success = every gold graph validates and renders to its reference, every corruption is caught by the right verifier (validator for structural, render-diff for semantic), and the dashboard renders the interactive node graph.
