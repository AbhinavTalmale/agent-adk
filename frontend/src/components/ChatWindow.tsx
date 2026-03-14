import { useRef, useEffect } from "react";
import type { Message, DeploymentInfo } from "../types";
import { MessageBubble } from "./MessageBubble";
import { ChatInput } from "./ChatInput";

interface ChatWindowProps {
  messages: Message[];
  isLoading: boolean;
  lastDeployment: DeploymentInfo | null;
  onSend: (message: string) => void;
}

export function ChatWindow({
  messages,
  isLoading,
  lastDeployment,
  onSend,
}: ChatWindowProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div style={styles.container}>
      {/* Messages area */}
      <div style={styles.messages}>
        {messages.length === 0 && (
          <div style={styles.welcome}>
            <h2 style={{ margin: 0 }}>AI Deploy Agent</h2>
            <p style={{ color: "#64748b" }}>
              Tell me what you want to deploy. I'll pick the right app and
              configuration.
            </p>
            <p style={{ color: "#94a3b8", fontSize: 13 }}>
              Try: "Deploy a Node.js API for user management" or "Launch a
              Python Flask API"
            </p>
          </div>
        )}
        {messages.map((msg, i) => {
          // Attach deployment info to the last assistant message that triggered it
          const isLastAssistant =
            msg.role === "assistant" &&
            lastDeployment &&
            i === messages.length - 1;
          return (
            <MessageBubble
              key={i}
              message={msg}
              deployment={isLastAssistant ? lastDeployment : null}
            />
          );
        })}
        {isLoading && (
          <div style={styles.loading}>
            <span style={styles.dot}>●</span> Thinking...
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input area */}
      <ChatInput onSend={onSend} disabled={isLoading} />
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    flex: 1,
    display: "flex",
    flexDirection: "column",
    height: "100%",
  },
  messages: {
    flex: 1,
    overflow: "auto",
    padding: "16px 0",
  },
  welcome: {
    textAlign: "center",
    padding: "60px 20px",
  },
  loading: {
    padding: "8px 16px",
    fontSize: 13,
    color: "#64748b",
  },
  dot: {
    animation: "pulse 1s infinite",
    color: "#2563eb",
  },
};
