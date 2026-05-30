import { tokens } from "../../styles/tokens";

interface SelectDropdownProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: { value: string; label: string }[];
  required?: boolean;
  error?: string;
  placeholder?: string;
}

export default function SelectDropdown({
  label,
  value,
  onChange,
  options,
  required = false,
  error,
  placeholder = "Seleccionar...",
}: SelectDropdownProps) {
  return (
    <div style={{ marginBottom: tokens.spacing.md }}>
      <label
        style={{
          display: "block",
          marginBottom: tokens.spacing.xs,
          fontSize: tokens.typography.label.size,
          fontWeight: tokens.typography.label.weight,
          lineHeight: tokens.typography.label.line_height,
          color: tokens.colors.text_primary,
        }}
      >
        {label}
        {required && <span style={{ color: tokens.colors.danger }}> *</span>}
      </label>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={required}
        style={{
          width: "100%",
          padding: tokens.spacing.sm,
          border: `1px solid ${error ? tokens.colors.danger : tokens.colors.border}`,
          borderRadius: tokens.border_radius.sm,
          fontSize: tokens.typography.body.default.size,
          lineHeight: tokens.typography.body.default.line_height,
          outline: "none",
          backgroundColor: tokens.colors.surface,
          cursor: "pointer",
          fontFamily: tokens.typography.font_family,
          transition: `border-color ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
        }}
        onFocus={(e) => {
          e.currentTarget.style.borderColor = tokens.colors.primary;
        }}
        onBlur={(e) => {
          e.currentTarget.style.borderColor = error
            ? tokens.colors.danger
            : tokens.colors.border;
        }}
      >
        <option value="">{placeholder}</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
      {error && (
        <span
          style={{
            display: "block",
            marginTop: tokens.spacing.xs,
            fontSize: tokens.typography.caption.size,
            color: tokens.colors.danger,
          }}
        >
          {error}
        </span>
      )}
    </div>
  );
}
