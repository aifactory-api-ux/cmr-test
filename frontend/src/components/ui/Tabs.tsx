import { useState } from "react";
import { tokens } from "../../styles/tokens";

interface TabItem {
  id: string;
  label: string;
  content: React.ReactNode;
}

interface TabsProps {
  items: TabItem[];
  defaultTab?: string;
}

export default function Tabs({ items, defaultTab }: TabsProps) {
  const [activeTab, setActiveTab] = useState(defaultTab || items[0]?.id);

  return (
    <div>
      <div
        style={{
          display: "flex",
          borderBottom: `1px solid ${tokens.colors.border}`,
          gap: tokens.spacing.xs,
        }}
      >
        {items.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveTab(item.id)}
            style={{
              padding: `${tokens.spacing.md} ${tokens.spacing.lg}`,
              border: "none",
              borderBottom: `2px solid ${activeTab === item.id ? tokens.colors.primary : "transparent"}`,
              background: "none",
              cursor: "pointer",
              fontSize: tokens.typography.body.default.size,
              fontWeight: activeTab === item.id ? 600 : 400,
              color:
                activeTab === item.id
                  ? tokens.colors.primary
                  : tokens.colors.text_secondary,
              transition: `all ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
              marginBottom: "-1px",
            }}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div style={{ paddingTop: tokens.spacing.md }}>
        {items.find((item) => item.id === activeTab)?.content}
      </div>
    </div>
  );
}
