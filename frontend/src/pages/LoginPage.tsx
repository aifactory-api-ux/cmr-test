import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { tokens } from "../styles/tokens";
import { useAuth } from "../hooks/useAuth";
import InputField from "../components/ui/InputField";
import CTAButton from "../components/ui/CTAButton";
import Card from "../components/ui/Card";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error de autenticación");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        backgroundColor: tokens.colors.background,
        fontFamily: tokens.typography.font_family,
      }}
    >
      <Card style={{ maxWidth: "400px", width: "100%" }}>
        <h1
          style={{
            textAlign: "center",
            marginBottom: tokens.spacing.xl,
            fontSize: tokens.typography.headings.h1.size,
            fontWeight: tokens.typography.headings.h1.weight,
            color: tokens.colors.text_primary,
          }}
        >
          CMR Test
        </h1>
        <form onSubmit={handleSubmit}>
          <InputField
            label="Email"
            value={email}
            onChange={setEmail}
            type="email"
            required
            placeholder="tu@email.com"
          />
          <InputField
            label="Contraseña"
            value={password}
            onChange={setPassword}
            type="password"
            required
            placeholder="••••••••"
          />
          {error && (
            <div
              style={{
                marginBottom: tokens.spacing.md,
                padding: tokens.spacing.sm,
                backgroundColor: `${tokens.colors.danger}20`,
                border: `1px solid ${tokens.colors.danger}`,
                borderRadius: tokens.border_radius.sm,
                color: tokens.colors.danger,
                fontSize: tokens.typography.body.small.size,
              }}
            >
              {error}
            </div>
          )}
          <CTAButton type="submit" disabled={isLoading}>
            {isLoading ? "Iniciando sesión..." : "Iniciar Sesión"}
          </CTAButton>
        </form>
        <div
          style={{
            marginTop: tokens.spacing.lg,
            padding: tokens.spacing.md,
            backgroundColor: tokens.colors.background,
            borderRadius: tokens.border_radius.sm,
            fontSize: tokens.typography.caption.size,
            color: tokens.colors.text_secondary,
          }}
        >
          <strong>Datos de prueba:</strong>
          <br />
          Email: juan.perez@apiux.cl
          <br />
          Contraseña: password123
        </div>
      </Card>
    </div>
  );
}
