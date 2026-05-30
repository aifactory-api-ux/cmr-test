import { tokens } from "../../styles/tokens";
import Badge from "./Badge";
import StatusIndicator from "./StatusIndicator";
import CTAButton from "./CTAButton";
import type { OpportunityBase, UserBase } from "../../types/models";

interface TableRowProps {
  opportunity: OpportunityBase;
  responsible?: UserBase;
  onEdit: (id: string) => void;
  onDelete: (id: string) => void;
  onView: (id: string) => void;
  rowIndex: number;
}

export default function TableRow({
  opportunity,
  responsible,
  onEdit,
  onDelete,
  onView,
  rowIndex,
}: TableRowProps) {
  const statusVariantMap: Record<string, "success" | "warning" | "danger" | "info" | "default"> = {
    nuevo: "info",
    en_proceso: "warning",
    negociacion: "info",
    ganado: "success",
    perdido: "danger",
    desactivado: "default",
  };

  const priorityVariantMap: Record<string, "danger" | "warning" | "default"> = {
    alta: "danger",
    media: "warning",
    baja: "default",
  };

  const formatCurrency = (value: number, currency: string) => {
    return `${currency} ${value.toLocaleString()}`;
  };

  const formatDate = (dateStr: string | undefined) => {
    if (!dateStr) return "-";
    return new Date(dateStr).toLocaleDateString("es-CL");
  };

  return (
    <tr
      style={{
        backgroundColor:
          rowIndex % 2 === 0 ? tokens.colors.surface : tokens.colors.background,
        borderBottom: `1px solid ${tokens.colors.border}`,
      }}
    >
      <td
        style={{
          padding: tokens.spacing.sm,
          borderRight: `1px solid ${tokens.colors.border}`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: tokens.spacing.sm }}>
          <StatusIndicator active={opportunity.active} />
          <span
            style={{
              fontWeight: 500,
              color: tokens.colors.text_primary,
              cursor: "pointer",
            }}
            onClick={() => onView(opportunity.id)}
          >
            {opportunity.title}
          </span>
        </div>
      </td>
      <td style={{ padding: tokens.spacing.sm, textAlign: "center" }}>
        <Badge
          label={opportunity.status.replace("_", " ")}
          variant={statusVariantMap[opportunity.status] || "default"}
        />
      </td>
      <td style={{ padding: tokens.spacing.sm, textAlign: "center" }}>
        <Badge
          label={opportunity.priority}
          variant={priorityVariantMap[opportunity.priority] || "default"}
        />
      </td>
      <td
        style={{
          padding: tokens.spacing.sm,
          textAlign: "right",
          fontVariantNumeric: "tabular-nums",
        }}
      >
        {formatCurrency(opportunity.estimated_value, opportunity.currency)}
      </td>
      <td style={{ padding: tokens.spacing.sm }}>
        <span style={{ color: tokens.colors.text_secondary }}>
          {responsible?.name || "-"}
        </span>
      </td>
      <td style={{ padding: tokens.spacing.sm }}>
        <span style={{ color: tokens.colors.text_secondary }}>
          {formatDate(opportunity.next_followup)}
        </span>
      </td>
      <td style={{ padding: tokens.spacing.sm }}>
        <div style={{ display: "flex", gap: tokens.spacing.xs }}>
          <CTAButton onClick={() => onEdit(opportunity.id)} variant="secondary">
            Editar
          </CTAButton>
          <CTAButton onClick={() => onDelete(opportunity.id)} variant="danger">
            Eliminar
          </CTAButton>
        </div>
      </td>
    </tr>
  );
}
