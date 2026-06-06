"use client";

import { useState, useEffect } from "react";
import dynamic from "next/dynamic";

const GraphViewer = dynamic(() => import("./GraphViewer"), { ssr: false });

export default function TaskDetail({ task }) {
  const [sel, setSel] = useState(0);
  useEffect(() => { setSel(0); }, [task && task.id]);
  if (!task) return <div className="card muted">Select a task.</div>;

  const c = task.candidates[Math.min(sel, task.candidates.length - 1)];

  return (
    <div className="card">
      <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 6 }}>
        <span className="pill cat">{task.category}</span>
        <span className="pill cat">{task.difficulty}</span>
      </div>
      <h2 style={{ marginTop: 0 }}>{task.id}</h2>
      <p style={{ marginTop: 0 }}>{task.prompt}</p>

      <div className="candtabs">
        {task.candidates.map((cc, i) => (
          <span key={cc.name} className={`candtab ${i === sel ? "active" : ""}`} onClick={() => setSel(i)}>
            <span style={{ color: cc.passed ? "var(--green)" : "var(--red)" }}>{cc.passed ? "✓" : "✗"}</span>{" "}
            {cc.name}
          </span>
        ))}
      </div>

      <GraphViewer key={c.name} graph={c.graph} issues={c.issues} />

      <div className={`verdict ${c.passed ? "pass" : "fail"}`}>
        {c.passed ? "VALID — " : "INVALID — "}{c.detail}
      </div>
      {c.failure_class && <p className="sub" style={{ marginTop: 8 }}><b>{c.failure_class}:</b> {c.description}</p>}
      {!c.failure_class && c.description && <p className="sub" style={{ marginTop: 8 }}>{c.description}</p>}
    </div>
  );
}
