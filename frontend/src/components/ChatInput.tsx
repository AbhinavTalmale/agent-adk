import { useState, type FormEvent } from "react";

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled: boolean;
}

export function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [text, setText] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setText("");
  };

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      <input
        type="text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder='Try: "Deploy a Node.js API for user management"'
        disabled={disabled}
        style={styles.input}
      />
      <button type="submit" disabled={disabled || !text.trim()} style={styles.button}>
        {disabled ? "..." : "Send"}
      </button>
    </form>
  );
}

const styles: Record<string, React.CSSProperties> = {
  form: {
    display: "flex",
    gap: 8,
    padding: 16,
    borderTop: "1px solid #e0e0e0",
    background: "#fff",
  },
  input: {
    flex: 1,
    padding: "10px 14px",
    fontSize: 14,
    border: "1px solid #d0d0d0",
    borderRadius: 8,
    outline: "none",
  },
  button: {
    padding: "10px 20px",
    fontSize: 14,
    border: "none",
    borderRadius: 8,
    background: "#2563eb",
    color: "#fff",
    cursor: "pointer",
    fontWeight: 600,
  },
};
