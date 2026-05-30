export const tokens = {
  colors: {
    primary: "#1A3A5C",
    primary_light: "#2E5A8F",
    primary_dark: "#0D1F33",
    secondary: "#00A3E0",
    secondary_light: "#33B8E6",
    secondary_dark: "#0077A3",
    background: "#F5F7FA",
    surface: "#FFFFFF",
    text_primary: "#1A1A2E",
    text_secondary: "#6B7280",
    text_on_primary: "#FFFFFF",
    border: "#E5E7EB",
    success: "#10B981",
    warning: "#F59E0B",
    danger: "#EF4444",
    info: "#3B82F6",
  },
  typography: {
    font_family: "Inter, system-ui, sans-serif",
    headings: {
      h1: {
        size: "28px",
        weight: 700,
        line_height: "1.3",
      },
      h2: {
        size: "22px",
        weight: 600,
        line_height: "1.35",
      },
      h3: {
        size: "18px",
        weight: 600,
        line_height: "1.4",
      },
      h4: {
        size: "16px",
        weight: 600,
        line_height: "1.4",
      },
    },
    body: {
      large: {
        size: "16px",
        weight: 400,
        line_height: "1.5",
      },
      default: {
        size: "14px",
        weight: 400,
        line_height: "1.5",
      },
      small: {
        size: "12px",
        weight: 400,
        line_height: "1.4",
      },
    },
    label: {
      size: "14px",
      weight: 500,
      line_height: "1.4",
    },
    caption: {
      size: "12px",
      weight: 400,
      line_height: "1.3",
    },
  },
  spacing: {
    xs: "4px",
    sm: "8px",
    md: "16px",
    lg: "24px",
    xl: "32px",
    "2xl": "48px",
  },
  border_radius: {
    sm: "4px",
    md: "8px",
    lg: "12px",
    full: "9999px",
  },
  shadows: {
    sm: "0 1px 2px rgba(0,0,0,0.05)",
    md: "0 4px 6px rgba(0,0,0,0.07)",
    lg: "0 10px 15px rgba(0,0,0,0.1)",
  },
  icon_style: "Outline icons, 20x20px default, stroke width 1.5, rounded caps",
  image_style: "No images required",
  motion: {
    duration_fast: "150ms",
    duration_normal: "250ms",
    easing: "ease-in-out",
  },
} as const;

export type Tokens = typeof tokens;
