"use client";

import { useMemo } from "react";
import ReactFlow, { Background, Controls } from "reactflow";
import "reactflow/dist/style.css";

function layout(graph) {
  const nodes = graph.nodes || [];
  const links = graph.links || [];
  const indeg = {}, adj = {};
  nodes.forEach((n) => { indeg[n.id] = 0; adj[n.id] = []; });
  links.forEach((l) => {
    const f = l.from[0], t = l.to[0];
    if (adj[f] && t in indeg) { adj[f].push(t); indeg[t]++; }
  });
  const layer = {}, indegCopy = { ...indeg };
  let frontier = nodes.filter((n) => indeg[n.id] === 0).map((n) => n.id);
  let d = 0; const seen = new Set();
  while (frontier.length) {
    const next = [];
    frontier.forEach((id) => {
      if (seen.has(id)) return;
      seen.add(id); layer[id] = d;
      adj[id].forEach((t) => { if (--indegCopy[t] === 0) next.push(t); });
    });
    frontier = next; d++;
  }
  const rowCount = {}, pos = {};
  nodes.forEach((n) => {
    const L = n.id in layer ? layer[n.id] : d;     // cycle leftovers in a final column
    const r = rowCount[L] || 0; rowCount[L] = r + 1;
    pos[n.id] = { x: L * 210, y: r * 88 };
  });
  return pos;
}

export default function GraphViewer({ graph, issues }) {
  const { nodes, edges } = useMemo(() => {
    const pos = layout(graph || {});
    const badNodes = new Set((issues || []).filter((i) => i.node).map((i) => i.node));
    const badLinks = new Set((issues || []).filter((i) => typeof i.link === "number").map((i) => i.link));
    const rfNodes = (graph.nodes || []).map((n) => ({
      id: n.id, position: pos[n.id] || { x: 0, y: 0 }, data: { label: n.type },
      className: `rf-node ${badNodes.has(n.id) ? "bad" : ""}`,
      sourcePosition: "right", targetPosition: "left",
    }));
    const rfEdges = (graph.links || []).map((l, i) => ({
      id: `e${i}`, source: l.from[0], target: l.to[0], label: `${l.from[1]}→${l.to[1]}`,
      animated: badLinks.has(i),
      style: { stroke: badLinks.has(i) ? "#f85149" : "#58a6ff", strokeWidth: badLinks.has(i) ? 2.5 : 1.5 },
      labelStyle: { fill: "#c9d1d9", fontSize: 9 }, labelBgStyle: { fill: "#0b0f14" },
    }));
    return { nodes: rfNodes, edges: rfEdges };
  }, [graph, issues]);

  return (
    <div className="flowwrap">
      <ReactFlow nodes={nodes} edges={edges} fitView proOptions={{ hideAttribution: true }}
        nodesDraggable={false} nodesConnectable={false} elementsSelectable={false} minZoom={0.2}>
        <Background color="#21262d" gap={18} />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
}
