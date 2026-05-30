import { tokens } from "../../styles/tokens";

interface TagProps {
  label: string;
  onRemove?: () => void;
}

export default function Tag({ label, onRemove }: TagProps) {
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: tokens.spacing.xs,
        padding: `${tokens.spacing.xs} ${tokens.spacing.sm}`,
        backgroundColor: tokens.colors.background,
        border: `1px solid ${tokens.colors.border}`,
        borderRadius: tokens.border_radius.full,
        fontSize: tokens.typography.caption.size,
        color: tokens.colors.text_secondary,
      }}
    >
      {label}
      {onRemove && (
        <button
          onClick={onRemove}
          style={{
            background: "none",
            border: "none",
            cursor: "pointer",
            padding: "0",
            display: "flex",
            alignItems: "center",
            color: tokens.colors.text_secondary,
            fontSize: "14px",
          }}
        >
          ×
        </button>
      )}
    </span>
  );
}
