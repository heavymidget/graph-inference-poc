export interface ReasoningNode {
  id: string;
  parent_id: string | null;
  node_type: string;
  content: string;
  confidence: number;
  created_by: string;
  timestamp: string;
  pinned: boolean;
}

export interface GraphResponse {
  nodes: ReasoningNode[];
  edges: { from: string; to: string }[];
}

export interface PathEntry {
  node: ReasoningNode;
  depth: number;
}
