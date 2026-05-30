import { tokens } from "../../styles/tokens";

interface BadgeProps {
  label: string;
  variant?: "success" | "warning" | "danger" | "info" | "default";
}

export default function Badge({ label, variant = "default" }: BadgeProps) {
  const colorMap: Record<NonNullable<BadgeProps["variant"]>, string> = {
    success: tokens.colors.success,
    warning: tokens.colors.warning,
    danger: tokens.colors.danger,
    info: tokens.colors.info,
    default: tokens.colors.text_secondary,
  };

  return (
    <span
      style={{
        display: "inline-block",
        padding: `${tokens.spacing.xs} ${tokens.spacing.sm}`,
        borderRadius: tokens.border_radius.full,
        backgroundColor: colorMap[variant],
        color: tokens.colors.text_on_primary,
        fontSize: tokens.typography.caption.size,
        fontWeight: 500,
        lineHeight: tokens.typography.caption.line_height,
      }}
    >
      {label}
    </span>
  );
}
