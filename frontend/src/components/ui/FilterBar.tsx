import { tokens } from "../../styles/tokens";
import type { Status, Priority } from "../../types/models";
import type { UserBase } from "../../types/models";
import SelectDropdown from "./SelectDropdown";
import CTAButton from "./CTAButton";

interface FilterBarProps {
  statusFilter: Status | "";
  priorityFilter: Priority | "";
  responsibleFilter: string;
  searchQuery: string;
  onStatusChange: (value: Status) => void;
  onPriorityChange: (value: Priority) => void;
  onResponsibleChange: (value: string) => void;
  onSearchChange: (value: string) => void;
  onClearFilters: () => void;
  users: UserBase[];
}

export default function FilterBar({
  statusFilter,
  priorityFilter,
  responsibleFilter,
  searchQuery,
  onStatusChange,
  onPriorityChange,
  onResponsibleChange,
  onSearchChange,
  onClearFilters,
  users,
}: FilterBarProps) {
  const statusOptions = [
    { value: "nuevo", label: "Nuevo" },
    { value: "en_proceso", label: "En Proceso" },
    { value: "negociacion", label: "Negociación" },
    { value: "ganado", label: "Ganado" },
    { value: "perdido", label: "Perdido" },
    { value: "desactivado", label: "Desactivado" },
  ];

  const priorityOptions = [
    { value: "alta", label: "Alta" },
    { value: "media", label: "Media" },
    { value: "baja", label: "Baja" },
  ];

  const userOptions = users.map((u) => ({
    value: u.id,
    label: u.name,
  }));

  return (
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        gap: tokens.spacing.md,
        padding: tokens.spacing.md,
        backgroundColor: tokens.colors.surface,
        borderRadius: tokens.border_radius.md,
        marginBottom: tokens.spacing.md,
        alignItems: "flex-end",
      }}
    >
      <div style={{ flex: "1 1 200px", minWidth: "150px" }}>
        <SelectDropdown
          label="Estado"
          value={statusFilter}
          onChange={(v) => onStatusChange(v as Status)}
          options={statusOptions}
        />
      </div>
      <div style={{ flex: "1 1 150px", minWidth: "150px" }}>
        <SelectDropdown
          label="Prioridad"
          value={priorityFilter}
          onChange={(v) => onPriorityChange(v as Priority)}
          options={priorityOptions}
        />
      </div>
      <div style={{ flex: "1 1 150px", minWidth: "150px" }}>
        <SelectDropdown
          label="Responsable"
          value={responsibleFilter}
          onChange={onResponsibleChange}
          options={userOptions}
          placeholder="Todos los responsables"
        />
      </div>
      <div style={{ flex: "2 1 250px", minWidth: "200px" }}>
        <label
          style={{
            display: "block",
            marginBottom: tokens.spacing.xs,
            fontSize: tokens.typography.label.size,
            fontWeight: tokens.typography.label.weight,
            color: tokens.colors.text_primary,
          }}
        >
          Buscar
        </label>
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="Buscar oportunidades..."
          style={{
            width: "100%",
            padding: tokens.spacing.sm,
            border: `1px solid ${tokens.colors.border}`,
            borderRadius: tokens.border_radius.sm,
            fontSize: tokens.typography.body.default.size,
            outline: "none",
            fontFamily: tokens.typography.font_family,
          }}
        />
      </div>
      <div>
        <CTAButton onClick={onClearFilters} variant="secondary">
          Limpiar Filtros
        </CTAButton>
      </div>
    </div>
  );
}
