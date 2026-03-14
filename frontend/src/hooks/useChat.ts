import { useState, useCallback } from "react";
import type { Message, DeploymentInfo } from "../types";
import { sendMessage, getConversation } from "../api";

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [lastDeployment, setLastDeployment] = useState<DeploymentInfo | null>(
    null
  );

  const send = useCallback(
    async (text: string) => {
      // Add user message to UI immediately (optimistic update)
      const userMsg: Message = {
        role: "user",
        content: text,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, userMsg]);
      setIsLoading(true);

      try {
        const res = await sendMessage(text, conversationId);
        setConversationId(res.conversation_id);

        // Add assistant reply
        const assistantMsg: Message = {
          role: "assistant",
          content: res.reply,
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, assistantMsg]);

        if (res.deployment) {
          setLastDeployment(res.deployment);
        }
      } catch (err) {
        // Show error as assistant message
        const errorMsg: Message = {
          role: "assistant",
          content: `Error: ${err instanceof Error ? err.message : "Something went wrong"}`,
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, errorMsg]);
      } finally {
        setIsLoading(false);
      }
    },
    [conversationId]
  );

  const startNewConversation = useCallback(() => {
    setMessages([]);
    setConversationId(null);
    setLastDeployment(null);
  }, []);

  const loadConversation = useCallback(async (id: string) => {
    setIsLoading(true);
    try {
      const conv = await getConversation(id);
      setConversationId(id);
      setMessages(conv.messages);
      setLastDeployment(
        conv.deployments.length > 0
          ? conv.deployments[conv.deployments.length - 1]
          : null
      );
    } catch (err) {
      console.error("Failed to load conversation:", err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  return {
    messages,
    conversationId,
    isLoading,
    lastDeployment,
    send,
    startNewConversation,
    loadConversation,
  };
}
