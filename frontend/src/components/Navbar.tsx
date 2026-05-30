import { Link } from "react-router-dom";
import { tokens } from "../styles/tokens";
import { useAuth } from "../hooks/useAuth";
import type { UserBase } from "../types/models";

interface NavbarProps {
  user?: UserBase | null;
}

export default function Navbar({ user }: NavbarProps) {
  const { logout } = useAuth();
  const currentUser = user;

  return (
    <nav
      style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        padding: `${tokens.spacing.md} ${tokens.spacing.lg}`,
        backgroundColor: tokens.colors.primary,
        color: tokens.colors.text_on_primary,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: tokens.spacing.lg }}>
        <Link
          to="/"
          style={{
            fontSize: tokens.typography.headings.h3.size,
            fontWeight: tokens.typography.headings.h3.weight,
            color: tokens.colors.text_on_primary,
            textDecoration: "none",
          }}
        >
          CMR Test
        </Link>
        <div style={{ display: "flex", gap: tokens.spacing.lg }}>
          <Link
            to="/"
            style={{
              color: tokens.colors.text_on_primary,
              textDecoration: "none",
              fontSize: tokens.typography.body.default.size,
            }}
          >
            Oportunidades
          </Link>
          <Link
            to="/ai-chat"
            style={{
              color: tokens.colors.text_on_primary,
              textDecoration: "none",
              fontSize: tokens.typography.body.default.size,
            }}
          >
            Chat IA
          </Link>
        </div>
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: tokens.spacing.md }}>
        <div
          style={{
            width: "32px",
            height: "32px",
            borderRadius: "50%",
            backgroundColor: tokens.colors.secondary,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: tokens.typography.body.default.size,
            fontWeight: 600,
          }}
        >
          {currentUser?.name?.charAt(0).toUpperCase() || "U"}
        </div>
        <span style={{ fontSize: tokens.typography.body.default.size }}>
          {currentUser?.name || "Usuario"}
        </span>
        <button
          onClick={logout}
          style={{
            padding: `${tokens.spacing.xs} ${tokens.spacing.md}`,
            border: `1px solid ${tokens.colors.text_on_primary}`,
            borderRadius: tokens.border_radius.md,
            background: "transparent",
            color: tokens.colors.text_on_primary,
            cursor: "pointer",
            fontSize: tokens.typography.body.small.size,
          }}
        >
          Cerrar Sesión
        </button>
      </div>
    </nav>
  );
}
