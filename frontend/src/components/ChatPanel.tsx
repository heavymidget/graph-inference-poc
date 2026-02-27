import { useCallback, useEffect, useRef, useState } from "react";
import { createRoot, fetchPath, reason, togglePin } from "../api";
import type { PathEntry } from "../types";

interface Props {
  selectedNodeId: string | null;
  onNewNode: (nodeId: string) => void;
  onRefresh: () => void;
}

export function ChatPanel({ selectedNodeId, onNewNode, onRefresh }: Props) {
  const [path, setPath] = useState<PathEntry[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  const loadPath = useCallback(async (nodeId: string) => {
    try {
      const p = await fetchPath(nodeId);
      setPath(p);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load path");
    }
  }, []);

  useEffect(() => {
    if (selectedNodeId) {
      loadPath(selectedNodeId);
    } else {
      setPath([]);
    }
  }, [selectedNodeId, loadPath]);

  useEffect(() => {
    scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight);
  }, [path]);

  const handleSend = async () => {
    const text = input.trim();
    if (!text) return;
    setError(null);
    setSending(true);

    try {
      if (!selectedNodeId) {
        const node = await createRoot(text);
        setInput("");
        onNewNode(node.id);
        onRefresh();
      } else {
        const node = await reason(selectedNodeId, text);
        setInput("");
        onNewNode(node.id);
        onRefresh();
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setSending(false);
    }
  };

  const handlePin = async (nodeId: string) => {
    await togglePin(nodeId);
    if (selectedNodeId) {
      loadPath(selectedNodeId);
    }
    onRefresh();
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        height: "100%",
        background: "#181825",
        fontFamily: "system-ui, sans-serif",
      }}
    >
      <div
        style={{
          padding: "12px 16px",
          borderBottom: "1px solid #313244",
          display: "flex",
          alignItems: "center",
          gap: 8,
        }}
      >
        <span style={{ color: "#cdd6f4", fontWeight: 600, fontSize: 14 }}>
          Reasoning Path
        </span>
        {selectedNodeId && (
          <span
            style={{
              color: "#6c7086",
              fontSize: 11,
              fontFamily: "monospace",
            }}
          >
            {selectedNodeId.slice(0, 8)}...
          </span>
        )}
        <button
          onClick={async () => {
            const content = "New reasoning thread";
            const node = await createRoot(content);
            onNewNode(node.id);
            onRefresh();
          }}
          style={{
            marginLeft: "auto",
            padding: "4px 10px",
            fontSize: 12,
            background: "#313244",
            color: "#cdd6f4",
            border: "1px solid #45475a",
            borderRadius: 4,
            cursor: "pointer",
          }}
        >
          + New Root
        </button>
      </div>

      <div
        ref={scrollRef}
        style={{
          flex: 1,
          overflowY: "auto",
          padding: "12px 16px",
          display: "flex",
          flexDirection: "column",
          gap: 10,
        }}
      >
        {path.length === 0 && !sending && (
          <div
            style={{
              color: "#6c7086",
              fontSize: 13,
              textAlign: "center",
              marginTop: 40,
            }}
          >
            {selectedNodeId
              ? "Loading..."
              : "Click a node on the graph, or type below to start a new conversation."}
          </div>
        )}

        {path.map(({ node }) => {
          const isHuman = node.created_by === "human";
          return (
            <div
              key={node.id}
              style={{
                alignSelf: isHuman ? "flex-end" : "flex-start",
                maxWidth: "85%",
              }}
            >
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 6,
                  marginBottom: 2,
                }}
              >
                <span
                  style={{
                    fontSize: 10,
                    color: "#9ca3af",
                    textTransform: "uppercase",
                  }}
                >
                  {node.node_type} / {node.created_by}
                </span>
                <button
                  onClick={() => handlePin(node.id)}
                  title={node.pinned ? "Unpin" : "Pin"}
                  style={{
                    background: "none",
                    border: "none",
                    cursor: "pointer",
                    fontSize: 11,
                    color: node.pinned ? "#f59e0b" : "#6c7086",
                    padding: 0,
                  }}
                >
                  {node.pinned ? "📌" : "pin"}
                </button>
              </div>
              <div
                style={{
                  background: isHuman ? "#3b82f6" : "#313244",
                  color: "#e4e4e7",
                  padding: "8px 12px",
                  borderRadius: isHuman ? "12px 12px 2px 12px" : "12px 12px 12px 2px",
                  fontSize: 13,
                  lineHeight: 1.5,
                  whiteSpace: "pre-wrap",
                  wordBreak: "break-word",
                }}
              >
                {node.content}
              </div>
            </div>
          );
        })}

        {sending && (
          <div style={{ color: "#6c7086", fontSize: 12, fontStyle: "italic" }}>
            Reasoning...
          </div>
        )}
      </div>

      {error && (
        <div
          style={{
            padding: "6px 16px",
            fontSize: 12,
            color: "#f38ba8",
            background: "#1e1e2e",
          }}
        >
          {error}
        </div>
      )}

      <div
        style={{
          padding: "10px 16px",
          borderTop: "1px solid #313244",
          display: "flex",
          gap: 8,
        }}
      >
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={
            selectedNodeId ? "Branch from this node..." : "Start a new conversation..."
          }
          disabled={sending}
          rows={2}
          style={{
            flex: 1,
            background: "#1e1e2e",
            color: "#cdd6f4",
            border: "1px solid #45475a",
            borderRadius: 6,
            padding: "8px 10px",
            fontSize: 13,
            resize: "none",
            fontFamily: "system-ui, sans-serif",
            outline: "none",
          }}
        />
        <button
          onClick={handleSend}
          disabled={sending || !input.trim()}
          style={{
            padding: "8px 16px",
            background: sending || !input.trim() ? "#45475a" : "#3b82f6",
            color: "#fff",
            border: "none",
            borderRadius: 6,
            cursor: sending || !input.trim() ? "not-allowed" : "pointer",
            fontSize: 13,
            fontWeight: 600,
            alignSelf: "flex-end",
          }}
        >
          Send
        </button>
      </div>
    </div>
  );
}
