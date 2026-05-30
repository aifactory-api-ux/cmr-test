import { tokens } from "../../styles/tokens";

interface ProgressBarProps {
  value: number;
  max?: number;
  label?: string;
}

export default function ProgressBar({
  value,
  max = 100,
  label,
}: ProgressBarProps) {
  const percentage = Math.min((value / max) * 100, 100);

  return (
    <div style={{ width: "100%" }}>
      {label && (
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            marginBottom: tokens.spacing.xs,
            fontSize: tokens.typography.caption.size,
            color: tokens.colors.text_secondary,
          }}
        >
          <span>{label}</span>
          <span>{Math.round(percentage)}%</span>
        </div>
      )}
      <div
        style={{
          width: "100%",
          height: "8px",
          backgroundColor: tokens.colors.border,
          borderRadius: tokens.border_radius.full,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: `${percentage}%`,
            height: "100%",
            backgroundColor: tokens.colors.primary,
            borderRadius: tokens.border_radius.full,
            transition: `width ${tokens.motion.duration_normal} ${tokens.motion.easing}`,
          }}
        />
      </div>
    </div>
  );
}
