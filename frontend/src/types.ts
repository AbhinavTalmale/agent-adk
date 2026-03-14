// Mirrors the Pydantic schemas from the backend (backend/schemas.py)

export interface Message {
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

export interface DeploymentInfo {
  id: string;
  app_type: "node-express-api" | "flask-api" | "dino-game" | "mario-game";
  template_size: "small" | "medium" | "large";
  container_name: string;
  port: number;
  status: "pending" | "running" | "stopped" | "failed";
  reasoning: string | null;
}

export interface ChatResponse {
  conversation_id: string;
  reply: string;
  deployment: DeploymentInfo | null;
}

export interface ConversationSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationDetail {
  id: string;
  title: string;
  messages: Message[];
  created_at: string;
  deployments: DeploymentInfo[];
}
