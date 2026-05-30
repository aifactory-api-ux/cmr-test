import { useState } from "react";
import { tokens } from "../../styles/tokens";
import CTAButton from "./CTAButton";

interface ExportButtonProps {
  onExportPDF: () => void;
  onExportHTML: () => void;
}

export default function ExportButton({
  onExportPDF,
  onExportHTML,
}: ExportButtonProps) {
  const [showMenu, setShowMenu] = useState(false);

  return (
    <div style={{ position: "relative" }}>
      <CTAButton onClick={() => setShowMenu(!showMenu)} variant="secondary">
        Exportar
      </CTAButton>
      {showMenu && (
        <div
          style={{
            position: "absolute",
            top: "100%",
            right: 0,
            marginTop: tokens.spacing.xs,
            backgroundColor: tokens.colors.surface,
            border: `1px solid ${tokens.colors.border}`,
            borderRadius: tokens.border_radius.md,
            boxShadow: tokens.shadows.md,
            zIndex: 100,
            minWidth: "150px",
          }}
        >
          <button
            onClick={() => {
              onExportPDF();
              setShowMenu(false);
            }}
            style={{
              display: "block",
              width: "100%",
              padding: `${tokens.spacing.sm} ${tokens.spacing.md}`,
              border: "none",
              background: "none",
              textAlign: "left",
              cursor: "pointer",
              fontSize: tokens.typography.body.default.size,
              color: tokens.colors.text_primary,
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.backgroundColor = tokens.colors.background;
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.backgroundColor = "transparent";
            }}
          >
            Exportar PDF
          </button>
          <button
            onClick={() => {
              onExportHTML();
              setShowMenu(false);
            }}
            style={{
              display: "block",
              width: "100%",
              padding: `${tokens.spacing.sm} ${tokens.spacing.md}`,
              border: "none",
              background: "none",
              textAlign: "left",
              cursor: "pointer",
              fontSize: tokens.typography.body.default.size,
              color: tokens.colors.text_primary,
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.backgroundColor = tokens.colors.background;
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.backgroundColor = "transparent";
            }}
          >
            Exportar HTML
          </button>
        </div>
      )}
    </div>
  );
}
