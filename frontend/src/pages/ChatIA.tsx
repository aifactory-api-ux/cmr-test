import { useState } from "react";
import { tokens } from "../styles/tokens";
import Navbar from "../components/Navbar";
import Card from "../components/ui/Card";
import ChatBubble from "../components/ui/ChatBubble";
import ChatInput from "../components/ui/ChatInput";
import { useAI } from "../hooks/useAI";
import { useAuth } from "../hooks/useAuth";

interface Message {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
}

export default function ChatIA() {
  const { user } = useAuth();
  const { queryAI, isLoading } = useAI();

  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      text: "Hola, soy tu asistente IA. Puedo ayudarte a consultar, resumir y priorizar las oportunidades de tu CRM. ¿En qué puedo ayudarte?",
      isUser: false,
      timestamp: new Date(),
    },
  ]);
  const [sessionError, setSessionError] = useState<string | null>(null);

  const handleSend = async (text: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      text,
      isUser: true,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setSessionError(null);

    try {
      const response = await queryAI({ question: text });
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: response.answer,
        isUser: false,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMessage]);
    } catch (err) {
      setSessionError(err instanceof Error ? err.message : "Error al consultar IA");
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        backgroundColor: tokens.colors.background,
        fontFamily: tokens.typography.font_family,
        display: "flex",
        flexDirection: "column",
      }}
    >
      <Navbar user={user} />
      <main
        style={{
          flex: 1,
          padding: tokens.spacing.lg,
          maxWidth: "800px",
          margin: "0 auto",
          width: "100%",
          display: "flex",
          flexDirection: "column",
        }}
      >
        <h1
          style={{
            fontSize: tokens.typography.headings.h1.size,
            fontWeight: tokens.typography.headings.h1.weight,
            color: tokens.colors.text_primary,
            marginBottom: tokens.spacing.lg,
          }}
        >
          Asistente IA
        </h1>

        <Card style={{ flex: 1, display: "flex", flexDirection: "column" }}>
          <div
            style={{
              flex: 1,
              overflowY: "auto",
              padding: tokens.spacing.md,
              display: "flex",
              flexDirection: "column",
              gap: tokens.spacing.md,
            }}
          >
            {messages.map((msg) => (
              <ChatBubble key={msg.id} message={msg.text} isUser={msg.isUser} />
            ))}
            {sessionError && (
              <div
                style={{
                  padding: tokens.spacing.sm,
                  backgroundColor: `${tokens.colors.danger}20`,
                  borderRadius: tokens.border_radius.sm,
                  color: tokens.colors.danger,
                  fontSize: tokens.typography.body.small.size,
                }}
              >
                {sessionError}
              </div>
            )}
          </div>

          <ChatInput onSend={handleSend} disabled={isLoading} />
        </Card>
      </main>
    </div>
  );
}
