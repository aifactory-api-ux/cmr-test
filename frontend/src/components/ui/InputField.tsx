import { tokens } from "../../styles/tokens";

interface InputFieldProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  type?: "text" | "email" | "password" | "number" | "date";
  required?: boolean;
  error?: string;
  textarea?: boolean;
  rows?: number;
}

export default function InputField({
  label,
  value,
  onChange,
  placeholder,
  type = "text",
  required = false,
  error,
  textarea = false,
  rows = 3,
}: InputFieldProps) {
  const inputStyles: React.CSSProperties = {
    width: "100%",
    padding: tokens.spacing.sm,
    border: `1px solid ${error ? tokens.colors.danger : tokens.colors.border}`,
    borderRadius: tokens.border_radius.sm,
    fontSize: tokens.typography.body.default.size,
    lineHeight: tokens.typography.body.default.line_height,
    outline: "none",
    transition: `border-color ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
    boxSizing: "border-box",
    fontFamily: tokens.typography.font_family,
  };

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
      {textarea ? (
        <textarea
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder={placeholder}
          rows={rows}
          style={{ ...inputStyles, resize: "vertical" }}
        />
      ) : (
        <input
          type={type}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder={placeholder}
          required={required}
          style={inputStyles}
          onFocus={(e) => {
            e.currentTarget.style.borderColor = tokens.colors.primary;
          }}
          onBlur={(e) => {
            e.currentTarget.style.borderColor = error
              ? tokens.colors.danger
              : tokens.colors.border;
          }}
        />
      )}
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
