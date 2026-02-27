import { useCallback, useState } from "react";
import { ReactFlowProvider } from "@xyflow/react";
import { GraphPanel } from "./components/GraphPanel";
import { ChatPanel } from "./components/ChatPanel";
import { useGraph } from "./hooks/useGraph";

function AppInner() {
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const graph = useGraph(selectedNodeId);

  const handleNodeClick = useCallback((nodeId: string) => {
    setSelectedNodeId(nodeId);
  }, []);

  const handleNewNode = useCallback((nodeId: string) => {
    setSelectedNodeId(nodeId);
  }, []);

  return (
    <div
      style={{
        display: "flex",
        height: "100vh",
        width: "100vw",
        background: "#11111b",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          flex: 1,
          borderRight: "1px solid #313244",
          position: "relative",
        }}
      >
        <GraphPanel graph={graph} onNodeClick={handleNodeClick} />
      </div>
      <div style={{ width: 480, minWidth: 360, flexShrink: 0 }}>
        <ChatPanel
          selectedNodeId={selectedNodeId}
          onNewNode={handleNewNode}
          onRefresh={graph.refresh}
        />
      </div>
    </div>
  );
}

export default function App() {
  return (
    <ReactFlowProvider>
      <AppInner />
    </ReactFlowProvider>
  );
}
