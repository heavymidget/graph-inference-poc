import { Handle, Position } from "@xyflow/react";
import type { NodeData } from "../hooks/useGraph";

const TYPE_COLORS: Record<string, string> = {
  prompt: "#3b82f6",
  response: "#10b981",
  analysis: "#f59e0b",
  observation: "#8b5cf6",
};

interface Props {
  data: NodeData;
}

export function NodeCard({ data }: Props) {
  const { reasoning, selected } = data;
  const color = TYPE_COLORS[reasoning.node_type] ?? "#6b7280";
  const preview =
    reasoning.content.length > 80
      ? reasoning.content.slice(0, 80) + "..."
      : reasoning.content;

  return (
    <div
      style={{
        background: "#1e1e2e",
        border: `2px solid ${selected ? "#f472b6" : color}`,
        borderRadius: 8,
        padding: "8px 12px",
        width: 200,
        fontFamily: "system-ui, sans-serif",
        boxShadow: selected ? "0 0 12px rgba(244,114,182,0.4)" : "none",
      }}
    >
      <Handle type="target" position={Position.Top} />
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 6,
          marginBottom: 4,
        }}
      >
        <span
          style={{
            background: color,
            color: "#fff",
            fontSize: 10,
            padding: "1px 6px",
            borderRadius: 4,
            fontWeight: 600,
            textTransform: "uppercase",
          }}
        >
          {reasoning.node_type}
        </span>
        {reasoning.pinned && (
          <span style={{ fontSize: 12 }} title="Pinned">
            📌
          </span>
        )}
        <span style={{ fontSize: 10, color: "#9ca3af", marginLeft: "auto" }}>
          {reasoning.created_by}
        </span>
      </div>
      <div style={{ fontSize: 11, color: "#d1d5db", lineHeight: 1.4 }}>
        {preview}
      </div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}
