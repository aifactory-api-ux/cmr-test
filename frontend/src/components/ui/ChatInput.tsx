import { useState } from "react";
import { tokens } from "../../styles/tokens";

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function ChatInput({ onSend, disabled = false }: ChatInputProps) {
  const [message, setMessage] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (message.trim() && !disabled) {
      onSend(message.trim());
      setMessage("");
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      style={{
        display: "flex",
        gap: tokens.spacing.sm,
        padding: tokens.spacing.md,
        backgroundColor: tokens.colors.surface,
        borderTop: `1px solid ${tokens.colors.border}`,
      }}
    >
      <textarea
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        placeholder="Escribe tu pregunta al asistente IA..."
        disabled={disabled}
        rows={2}
        style={{
          flex: 1,
          padding: tokens.spacing.sm,
          border: `1px solid ${tokens.colors.border}`,
          borderRadius: tokens.border_radius.sm,
          fontSize: tokens.typography.body.default.size,
          fontFamily: tokens.typography.font_family,
          resize: "none",
          outline: "none",
        }}
        onFocus={(e) => {
          e.currentTarget.style.borderColor = tokens.colors.primary;
        }}
        onBlur={(e) => {
          e.currentTarget.style.borderColor = tokens.colors.border;
        }}
      />
      <button
        type="submit"
        disabled={disabled || !message.trim()}
        style={{
          padding: tokens.spacing.md,
          borderRadius: tokens.border_radius.md,
          border: "none",
          backgroundColor: disabled
            ? tokens.colors.border
            : tokens.colors.primary,
          color: tokens.colors.text_on_primary,
          cursor: disabled ? "not-allowed" : "pointer",
          fontWeight: 500,
          alignSelf: "flex-end",
        }}
      >
        Enviar
      </button>
    </form>
  );
}
