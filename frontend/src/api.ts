import type { GraphResponse, PathEntry, ReasoningNode } from "./types";

const BASE = "http://localhost:8000";

async function request<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`${res.status}: ${detail}`);
  }
  return res.json();
}

export function fetchGraph(): Promise<GraphResponse> {
  return request<GraphResponse>("/graph");
}

export function fetchPath(nodeId: string): Promise<PathEntry[]> {
  return request<PathEntry[]>(`/path/${nodeId}`);
}

export function createRoot(content: string): Promise<ReasoningNode> {
  return request<ReasoningNode>("/root", {
    method: "POST",
    body: JSON.stringify({ content }),
  });
}

export function reason(
  nodeId: string,
  content: string,
): Promise<ReasoningNode> {
  return request<ReasoningNode>(`/reason/${nodeId}`, {
    method: "POST",
    body: JSON.stringify({ content }),
  });
}

export function togglePin(nodeId: string): Promise<ReasoningNode> {
  return request<ReasoningNode>(`/node/${nodeId}/pin`, {
    method: "POST",
  });
}
