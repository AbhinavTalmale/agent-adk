import { useEffect, useState } from "react";
import type { ConversationSummary } from "../types";
import { getConversations } from "../api";

interface ConversationListProps {
  activeId: string | null;
  onSelect: (id: string) => void;
  onNewChat: () => void;
}

export function ConversationList({
  activeId,
  onSelect,
  onNewChat,
}: ConversationListProps) {
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);

  // Fetch conversations on mount and when activeId changes (new conversation created)
  useEffect(() => {
    getConversations()
      .then(setConversations)
      .catch((err) => console.error("Failed to load conversations:", err));
  }, [activeId]);

  return (
    <div style={styles.sidebar}>
      <button onClick={onNewChat} style={styles.newBtn}>
        + New Chat
      </button>
      <div style={styles.list}>
        {conversations.map((conv) => (
          <div
            key={conv.id}
            onClick={() => onSelect(conv.id)}
            style={{
              ...styles.item,
              background: conv.id === activeId ? "#e2e8f0" : "transparent",
            }}
          >
            <div style={styles.title}>{conv.title}</div>
            <div style={styles.date}>
              {new Date(conv.updated_at).toLocaleDateString()}
            </div>
          </div>
        ))}
        {conversations.length === 0 && (
          <div style={styles.empty}>No conversations yet</div>
        )}
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  sidebar: {
    width: 260,
    borderRight: "1px solid #e0e0e0",
    display: "flex",
    flexDirection: "column",
    background: "#f8fafc",
  },
  newBtn: {
    margin: 12,
    padding: "10px 16px",
    fontSize: 14,
    border: "1px solid #d0d0d0",
    borderRadius: 8,
    background: "#fff",
    cursor: "pointer",
    fontWeight: 600,
  },
  list: {
    flex: 1,
    overflow: "auto",
  },
  item: {
    padding: "10px 16px",
    cursor: "pointer",
    borderBottom: "1px solid #f0f0f0",
  },
  title: {
    fontSize: 13,
    fontWeight: 500,
    overflow: "hidden",
    textOverflow: "ellipsis",
    whiteSpace: "nowrap",
  },
  date: {
    fontSize: 11,
    color: "#94a3b8",
    marginTop: 2,
  },
  empty: {
    padding: 16,
    fontSize: 13,
    color: "#94a3b8",
    textAlign: "center",
  },
};
