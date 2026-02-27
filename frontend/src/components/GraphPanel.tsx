import {
  ReactFlow,
  Background,
  Controls,
  type NodeMouseHandler,
  type NodeTypes,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { NodeCard } from "./NodeCard";
import type { useGraph } from "../hooks/useGraph";

const nodeTypes: NodeTypes = {
  nodeCard: NodeCard,
};

interface Props {
  graph: ReturnType<typeof useGraph>;
  onNodeClick: (nodeId: string) => void;
}

export function GraphPanel({ graph, onNodeClick }: Props) {
  const handleNodeClick: NodeMouseHandler = (_event, node) => {
    onNodeClick(node.id);
  };

  return (
    <div style={{ width: "100%", height: "100%" }}>
      <ReactFlow
        nodes={graph.nodes}
        edges={graph.edges}
        nodeTypes={nodeTypes}
        onNodeClick={handleNodeClick}
        fitView
        colorMode="dark"
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={20} />
        <Controls />
      </ReactFlow>
      {graph.loading && (
        <div
          style={{
            position: "absolute",
            top: 8,
            left: 8,
            color: "#9ca3af",
            fontSize: 12,
          }}
        >
          Loading graph...
        </div>
      )}
    </div>
  );
}
