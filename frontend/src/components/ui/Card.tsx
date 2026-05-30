import { tokens } from "../../styles/tokens";

interface CardProps {
  children: React.ReactNode;
  style?: React.CSSProperties;
}

export default function Card({ children, style }: CardProps) {
  return (
    <div
      style={{
        padding: tokens.spacing.md,
        borderRadius: tokens.border_radius.md,
        backgroundColor: tokens.colors.surface,
        boxShadow: tokens.shadows.md,
        ...style,
      }}
    >
      {children}
    </div>
  );
}
