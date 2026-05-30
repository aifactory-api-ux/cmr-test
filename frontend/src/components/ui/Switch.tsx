import { tokens } from "../../styles/tokens";

interface SwitchProps {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label?: string;
  disabled?: boolean;
}

export default function Switch({
  checked,
  onChange,
  label,
  disabled = false,
}: SwitchProps) {
  return (
    <label
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: tokens.spacing.sm,
        cursor: disabled ? "not-allowed" : "pointer",
        opacity: disabled ? 0.5 : 1,
      }}
    >
      <div
        onClick={() => !disabled && onChange(!checked)}
        style={{
          width: "44px",
          height: "24px",
          borderRadius: tokens.border_radius.full,
          backgroundColor: checked
            ? tokens.colors.primary
            : tokens.colors.border,
          position: "relative",
          transition: `background-color ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
        }}
      >
        <div
          style={{
            width: "18px",
            height: "18px",
            borderRadius: "50%",
            backgroundColor: tokens.colors.surface,
            position: "absolute",
            top: "3px",
            left: checked ? "23px" : "3px",
            transition: `left ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
            boxShadow: tokens.shadows.sm,
          }}
        />
      </div>
      {label && (
        <span
          style={{
            fontSize: tokens.typography.body.default.size,
            color: tokens.colors.text_primary,
          }}
        >
          {label}
        </span>
      )}
    </label>
  );
}
