import { tokens } from "../../styles/tokens";

interface ChatBubbleProps {
  message: string;
  isUser: boolean;
}

export default function ChatBubble({ message, isUser }: ChatBubbleProps) {
  return (
    <div
      style={{
        display: "flex",
        justifyContent: isUser ? "flex-end" : "flex-start",
        marginBottom: tokens.spacing.md,
      }}
    >
      <div
        style={{
          maxWidth: "70%",
          padding: tokens.spacing.md,
          borderRadius: tokens.border_radius.lg,
          backgroundColor: isUser
            ? tokens.colors.primary
            : tokens.colors.surface,
          border: isUser ? "none" : `1px solid ${tokens.colors.border}`,
          color: isUser
            ? tokens.colors.text_on_primary
            : tokens.colors.text_primary,
          boxShadow: tokens.shadows.sm,
        }}
      >
        {message}
      </div>
    </div>
  );
}
