// API client — fetch wrappers for the FastAPI backend.
// All requests go to /api/* which Vite proxies to the backend.

import type {
  ChatResponse,
  ConversationSummary,
  ConversationDetail,
  DeploymentInfo,
} from "./types";

const BASE = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(`API error ${res.status}: ${err}`);
  }
  return res.json();
}

// --- Chat ---

export function sendMessage(
  message: string,
  conversationId: string | null
): Promise<ChatResponse> {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify({ message, conversation_id: conversationId }),
  });
}

// --- Conversations ---

export function getConversations(): Promise<ConversationSummary[]> {
  return request("/conversations");
}

export function getConversation(id: string): Promise<ConversationDetail> {
  return request(`/conversations/${id}`);
}

// --- Deployments ---

export function getDeployments(): Promise<DeploymentInfo[]> {
  return request("/deployments");
}

export function stopDeployment(id: string): Promise<DeploymentInfo> {
  return request(`/deployments/${id}/stop`, { method: "POST" });
}
