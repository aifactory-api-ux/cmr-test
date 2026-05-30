import { tokens } from "../../styles/tokens";

interface CTAButtonProps {
  children: React.ReactNode;
  onClick?: () => void;
  type?: "button" | "submit" | "reset";
  disabled?: boolean;
  variant?: "primary" | "secondary" | "danger";
}

export default function CTAButton({
  children,
  onClick,
  type = "button",
  disabled = false,
  variant = "primary",
}: CTAButtonProps) {
  const variantMap = {
    primary: tokens.colors.primary,
    secondary: tokens.colors.secondary,
    danger: tokens.colors.danger,
  };

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      style={{
        padding: "10px 20px",
        borderRadius: tokens.border_radius.md,
        border: "none",
        backgroundColor: disabled
          ? tokens.colors.border
          : variantMap[variant],
        color: tokens.colors.text_on_primary,
        fontSize: tokens.typography.body.default.size,
        fontWeight: 500,
        cursor: disabled ? "not-allowed" : "pointer",
        transition: `background-color ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
      }}
      onMouseOver={(e) => {
        if (!disabled) {
          e.currentTarget.style.opacity = "0.9";
        }
      }}
      onMouseOut={(e) => {
        e.currentTarget.style.opacity = "1";
      }}
    >
      {children}
    </button>
  );
}
