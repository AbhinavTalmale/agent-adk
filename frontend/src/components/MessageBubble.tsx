import type { Message, DeploymentInfo } from "../types";
import { DeploymentStatus } from "./DeploymentStatus";

interface MessageBubbleProps {
  message: Message;
  deployment?: DeploymentInfo | null;
}

export function MessageBubble({ message, deployment }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div
      style={{
        ...styles.wrapper,
        justifyContent: isUser ? "flex-end" : "flex-start",
      }}
    >
      <div
        style={{
          ...styles.bubble,
          background: isUser ? "#2563eb" : "#f1f5f9",
          color: isUser ? "#fff" : "#1e293b",
          borderBottomRightRadius: isUser ? 4 : 16,
          borderBottomLeftRadius: isUser ? 16 : 4,
        }}
      >
        <div style={{ whiteSpace: "pre-wrap" }}>{message.content}</div>
        {deployment && <DeploymentStatus deployment={deployment} />}
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  wrapper: {
    display: "flex",
    padding: "4px 16px",
  },
  bubble: {
    maxWidth: "75%",
    padding: "10px 14px",
    borderRadius: 16,
    fontSize: 14,
    lineHeight: 1.5,
  },
};
