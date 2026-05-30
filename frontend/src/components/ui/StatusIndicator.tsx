import { tokens } from "../../styles/tokens";

interface StatusIndicatorProps {
  active: boolean;
}

export default function StatusIndicator({ active }: StatusIndicatorProps) {
  return (
    <span
      style={{
        display: "inline-block",
        width: "10px",
        height: "10px",
        borderRadius: "50%",
        backgroundColor: active
          ? tokens.colors.success
          : tokens.colors.danger,
      }}
      title={active ? "Activo" : "Inactivo"}
    />
  );
}
