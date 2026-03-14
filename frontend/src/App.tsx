import { useChat } from "./hooks/useChat";
import { ChatWindow } from "./components/ChatWindow";
import { ConversationList } from "./components/ConversationList";

export default function App() {
  const {
    messages,
    conversationId,
    isLoading,
    lastDeployment,
    send,
    startNewConversation,
    loadConversation,
  } = useChat();

  return (
    <div style={styles.app}>
      <ConversationList
        activeId={conversationId}
        onSelect={loadConversation}
        onNewChat={startNewConversation}
      />
      <ChatWindow
        messages={messages}
        isLoading={isLoading}
        lastDeployment={lastDeployment}
        onSend={send}
      />
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  app: {
    display: "flex",
    height: "100vh",
    fontFamily:
      '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  },
};
