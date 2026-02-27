import { useCallback, useEffect, useState } from "react";
import type { Edge, Node } from "@xyflow/react";
import { fetchGraph } from "../api";
import { applyDagreLayout } from "../layout";
import type { ReasoningNode } from "../types";

export interface NodeData extends Record<string, unknown> {
  reasoning: ReasoningNode;
  selected: boolean;
}

export function useGraph(selectedNodeId: string | null) {
  const [nodes, setNodes] = useState<Node<NodeData>[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);
  const [loading, setLoading] = useState(false);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchGraph();

      const rfNodes: Node<NodeData>[] = data.nodes.map((n) => ({
        id: n.id,
        type: "nodeCard",
        position: { x: 0, y: 0 },
        data: { reasoning: n, selected: n.id === selectedNodeId },
      }));

      const rfEdges: Edge[] = data.edges.map((e) => ({
        id: `${e.from}-${e.to}`,
        source: e.from,
        target: e.to,
        animated: true,
      }));

      const laid = applyDagreLayout(rfNodes, rfEdges);
      setNodes(laid.nodes as Node<NodeData>[]);
      setEdges(laid.edges);
    } finally {
      setLoading(false);
    }
  }, [selectedNodeId]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return { nodes, edges, loading, refresh };
}
