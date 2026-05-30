import { tokens } from "../../styles/tokens";

interface ChipProps {
  label: string;
  selected?: boolean;
  onClick?: () => void;
}

export default function Chip({ label, selected = false, onClick }: ChipProps) {
  return (
    <button
      onClick={onClick}
      style={{
        padding: `${tokens.spacing.xs} ${tokens.spacing.md}`,
        borderRadius: tokens.border_radius.full,
        border: `1px solid ${selected ? tokens.colors.primary : tokens.colors.border}`,
        backgroundColor: selected ? tokens.colors.primary : tokens.colors.surface,
        color: selected ? tokens.colors.text_on_primary : tokens.colors.text_primary,
        fontSize: tokens.typography.body.small.size,
        cursor: "pointer",
        transition: `all ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
      }}
    >
      {label}
    </button>
  );
}
