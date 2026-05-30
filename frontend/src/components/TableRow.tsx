import { tokens } from '../styles/tokens';
import type { OpportunityBase, UserBase } from '../types/models';

interface TableRowProps {
  opportunity: OpportunityBase;
  responsible?: UserBase;
  onEdit: (id: string) => void;
  onDelete: (id: string) => void;
  onView: (id: string) => void;
}

const statusStyles: Record<string, { bg: string; text: string }> = {
  nuevo: { bg: '#DBEAFE', text: '#1E40AF' },
  en_proceso: { bg: '#FEF3C7', text: '#92400E' },
  negociacion: { bg: '#DBEAFE', text: '#1E40AF' },
  ganado: { bg: '#D1FAE5', text: '#065F46' },
  perdido: { bg: '#FEE2E2', text: '#991B1B' },
  desactivado: { bg: '#F3F4F6', text: '#6B7280' },
};

const priorityStyles: Record<string, { bg: string; text: string }> = {
  alta: { bg: '#FEE2E2', text: '#991B1B' },
  media: { bg: '#FEF3C7', text: '#92400E' },
  baja: { bg: '#F3F4F6', text: '#6B7280' },
};

export default function TableRow({
  opportunity,
  responsible,
  onEdit,
  onDelete,
  onView,
}: TableRowProps) {
  const statusStyle = statusStyles[opportunity.status] || statusStyles.nuevo;
  const priorityStyle = priorityStyles[opportunity.priority] || priorityStyles.media;

  const formatCurrency = (value: number, currency: string) => {
    return `${currency} ${value.toLocaleString('es-CL')}`;
  };

  const formatDate = (dateStr: string | undefined) => {
    if (!dateStr) return '-';
    return new Date(dateStr).toLocaleDateString('es-CL', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
    });
  };

  return (
    <tr
      style={{
        backgroundColor: tokens.colors.surface,
        borderBottom: `1px solid ${tokens.colors.border}`,
        transition: `background-color ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
        cursor: 'pointer',
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.backgroundColor = tokens.colors.background;
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.backgroundColor = tokens.colors.surface;
      }}
    >
      <td
        style={{
          padding: '12px 16px',
          color: tokens.colors.text_primary,
          fontSize: tokens.typography.body.default.size,
          fontWeight: 600,
        }}
      >
        <span
          onClick={() => onView(opportunity.id)}
          style={{ cursor: 'pointer', color: tokens.colors.text_primary }}
        >
          {opportunity.title}
        </span>
      </td>
      <td style={{ padding: '12px 16px', textAlign: 'center' }}>
        <span
          style={{
            display: 'inline-block',
            padding: `4px 12px`,
            borderRadius: tokens.border_radius.full,
            fontSize: tokens.typography.caption.size,
            fontWeight: 500,
            backgroundColor: statusStyle.bg,
            color: statusStyle.text,
            textTransform: 'capitalize',
          }}
        >
          {opportunity.status.replace('_', ' ')}
        </span>
      </td>
      <td style={{ padding: '12px 16px', textAlign: 'center' }}>
        <span
          style={{
            display: 'inline-block',
            padding: `4px 12px`,
            borderRadius: tokens.border_radius.full,
            fontSize: tokens.typography.caption.size,
            fontWeight: 500,
            backgroundColor: priorityStyle.bg,
            color: priorityStyle.text,
            textTransform: 'capitalize',
          }}
        >
          {opportunity.priority}
        </span>
      </td>
      <td
        style={{
          padding: '12px 16px',
          textAlign: 'right',
          fontVariantNumeric: 'tabular-nums',
          color: tokens.colors.text_primary,
          fontSize: tokens.typography.body.default.size,
        }}
      >
        {formatCurrency(opportunity.estimated_value, opportunity.currency)}
      </td>
      <td
        style={{
          padding: '12px 16px',
          color: tokens.colors.text_secondary,
          fontSize: tokens.typography.body.default.size,
        }}
      >
        {responsible?.name || '-'}
      </td>
      <td
        style={{
          padding: '12px 16px',
          color: tokens.colors.text_secondary,
          fontSize: tokens.typography.body.default.size,
        }}
      >
        {formatDate(opportunity.next_followup)}
      </td>
      <td style={{ padding: '12px 16px' }}>
        <div style={{ display: 'flex', gap: tokens.spacing.sm }}>
          <button
            onClick={() => onEdit(opportunity.id)}
            style={{
              padding: `${tokens.spacing.xs} ${tokens.spacing.md}`,
              border: `1px solid ${tokens.colors.primary}`,
              borderRadius: tokens.border_radius.sm,
              backgroundColor: 'transparent',
              color: tokens.colors.primary,
              fontSize: tokens.typography.body.small.size,
              fontWeight: 500,
              cursor: 'pointer',
              transition: `all ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.backgroundColor = tokens.colors.primary;
              e.currentTarget.style.color = tokens.colors.text_on_primary;
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.backgroundColor = 'transparent';
              e.currentTarget.style.color = tokens.colors.primary;
            }}
          >
            Editar
          </button>
          <button
            onClick={() => onDelete(opportunity.id)}
            style={{
              padding: `${tokens.spacing.xs} ${tokens.spacing.md}`,
              border: `1px solid ${tokens.colors.danger}`,
              borderRadius: tokens.border_radius.sm,
              backgroundColor: 'transparent',
              color: tokens.colors.danger,
              fontSize: tokens.typography.body.small.size,
              fontWeight: 500,
              cursor: 'pointer',
              transition: `all ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.backgroundColor = tokens.colors.danger;
              e.currentTarget.style.color = tokens.colors.text_on_primary;
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.backgroundColor = 'transparent';
              e.currentTarget.style.color = tokens.colors.danger;
            }}
          >
            Eliminar
          </button>
        </div>
      </td>
    </tr>
  );
}