import { useEffect, useRef } from "react";
import { tokens } from "../../styles/tokens";
import CTAButton from "./CTAButton";

interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
  onConfirm?: () => void;
  confirmLabel?: string;
  showCancel?: boolean;
}

export default function Modal({
  isOpen,
  onClose,
  title,
  children,
  onConfirm,
  confirmLabel = "Confirmar",
  showCancel = true,
}: ModalProps) {
  const modalRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === "Escape" && isOpen) {
        onClose();
      }
    };

    if (isOpen) {
      document.addEventListener("keydown", handleEscape);
      document.body.style.overflow = "hidden";
    }

    return () => {
      document.removeEventListener("keydown", handleEscape);
      document.body.style.overflow = "";
    };
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const handleOverlayClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div
      onClick={handleOverlayClick}
      style={{
        position: "fixed",
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: "rgba(0, 0, 0, 0.5)",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        zIndex: 1000,
      }}
    >
      <div
        ref={modalRef}
        style={{
          backgroundColor: tokens.colors.surface,
          borderRadius: tokens.border_radius.lg,
          padding: tokens.spacing.lg,
          maxWidth: "500px",
          width: "90%",
          maxHeight: "90vh",
          overflowY: "auto",
          boxShadow: tokens.shadows.lg,
        }}
      >
        <h2
          style={{
            marginTop: 0,
            marginBottom: tokens.spacing.md,
            fontSize: tokens.typography.headings.h3.size,
            fontWeight: tokens.typography.headings.h3.weight,
            color: tokens.colors.text_primary,
          }}
        >
          {title}
        </h2>
        <div style={{ marginBottom: tokens.spacing.lg }}>{children}</div>
        <div
          style={{
            display: "flex",
            justifyContent: "flex-end",
            gap: tokens.spacing.sm,
          }}
        >
          {showCancel && (
            <CTAButton onClick={onClose} variant="secondary">
              Cancelar
            </CTAButton>
          )}
          {onConfirm && (
            <CTAButton onClick={onConfirm} variant="danger">
              {confirmLabel}
            </CTAButton>
          )}
        </div>
      </div>
    </div>
  );
}
