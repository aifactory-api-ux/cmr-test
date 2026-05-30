import { tokens } from "../../styles/tokens";
import { Link } from "react-router-dom";

interface BreadcrumbItem {
  label: string;
  path?: string;
}

interface BreadcrumbProps {
  items: BreadcrumbItem[];
}

export default function Breadcrumb({ items }: BreadcrumbProps) {
  return (
    <nav aria-label="breadcrumb">
      <ol
        style={{
          display: "flex",
          alignItems: "center",
          gap: tokens.spacing.sm,
          listStyle: "none",
          margin: 0,
          padding: 0,
          fontSize: tokens.typography.body.small.size,
        }}
      >
        {items.map((item, index) => (
          <li
            key={index}
            style={{
              display: "flex",
              alignItems: "center",
              gap: tokens.spacing.sm,
            }}
          >
            {index > 0 && (
              <span style={{ color: tokens.colors.text_secondary }}>
                /
              </span>
            )}
            {item.path ? (
              <Link
                to={item.path}
                style={{
                  color: tokens.colors.secondary,
                  textDecoration: "none",
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.textDecoration = "underline";
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.textDecoration = "none";
                }}
              >
                {item.label}
              </Link>
            ) : (
              <span style={{ color: tokens.colors.text_secondary }}>
                {item.label}
              </span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}
