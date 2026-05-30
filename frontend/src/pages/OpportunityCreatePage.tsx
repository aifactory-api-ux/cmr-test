import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { tokens } from "../styles/tokens";
import Navbar from "../components/Navbar";
import Card from "../components/ui/Card";
import InputField from "../components/ui/InputField";
import SelectDropdown from "../components/ui/SelectDropdown";
import CTAButton from "../components/ui/CTAButton";
import Breadcrumb from "../components/ui/Breadcrumb";
import { useOpportunities } from "../hooks/useOpportunities";
import { useAuth } from "../hooks/useAuth";
import type { Status, Priority, Currency, UserBase, OpportunityCreate } from "../types/models";

export default function OpportunityCreatePage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const { createOpportunity, getUsers } = useOpportunities();

  const [users, setUsers] = useState<UserBase[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [status, setStatus] = useState<Status | "">("");
  const [priority, setPriority] = useState<Priority | "">("");
  const [estimatedValue, setEstimatedValue] = useState("");
  const [currency, setCurrency] = useState<Currency>("CLP");
  const [responsibleId, setResponsibleId] = useState("");
  const [nextFollowup, setNextFollowup] = useState("");
  const [observations, setObservations] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [apiError, setApiError] = useState<string | null>(null);

  useEffect(() => {
    getUsers().then(setUsers).catch(console.error);
  }, [getUsers]);

  const statusOptions = [
    { value: "nuevo", label: "Nuevo" },
    { value: "en_proceso", label: "En Proceso" },
    { value: "negociacion", label: "Negociación" },
    { value: "ganado", label: "Ganado" },
    { value: "perdido", label: "Perdido" },
  ];

  const priorityOptions = [
    { value: "alta", label: "Alta" },
    { value: "media", label: "Media" },
    { value: "baja", label: "Baja" },
  ];

  const currencyOptions = [
    { value: "CLP", label: "CLP" },
    { value: "USD", label: "USD" },
    { value: "EUR", label: "EUR" },
    { value: "MXN", label: "MXN" },
  ];

  const userOptions = users.map((u) => ({ value: u.id, label: u.name }));

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};
    if (!title.trim()) {
      newErrors.title = "El título es requerido";
    }
    if (!status) {
      newErrors.status = "El estado es requerido";
    }
    if (!priority) {
      newErrors.priority = "La prioridad es requerida";
    }
    if (!estimatedValue || parseFloat(estimatedValue) <= 0) {
      newErrors.estimatedValue = "El valor estimado debe ser mayor a 0";
    }
    if (!responsibleId) {
      newErrors.responsibleId = "El responsable es requerido";
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validate()) return;

    setIsLoading(true);
    setApiError(null);
    try {
      const data: OpportunityCreate = {
        title: title.trim(),
        description: description.trim() || undefined,
        status: status as Status,
        priority: priority as Priority,
        estimated_value: parseFloat(estimatedValue),
        currency,
        responsible_id: responsibleId,
        next_followup: nextFollowup || undefined,
        observations: observations.trim() || undefined,
      };
      await createOpportunity(data);
      navigate("/");
    } catch (err) {
      const message = err instanceof Error ? err.message : "Error al crear la oportunidad";
      setApiError(message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        backgroundColor: tokens.colors.background,
        fontFamily: tokens.typography.font_family,
      }}
    >
      <Navbar user={user} />
      <main
        style={{
          padding: tokens.spacing.lg,
          maxWidth: "480px",
          margin: "0 auto",
          width: "100%",
          boxSizing: "border-box",
        }}
      >
        <Breadcrumb
          items={[
            { label: "Oportunidades", path: "/" },
            { label: "Crear Oportunidad" },
          ]}
        />

        <h1
          style={{
            fontSize: tokens.typography.headings.h2.size,
            fontWeight: tokens.typography.headings.h2.weight,
            lineHeight: tokens.typography.headings.h2.line_height,
            color: tokens.colors.text_primary,
            marginTop: tokens.spacing.lg,
            marginBottom: tokens.spacing.lg,
          }}
        >
          Crear Nueva Oportunidad
        </h1>

        {apiError && (
          <div
            style={{
              padding: tokens.spacing.md,
              marginBottom: tokens.spacing.md,
              backgroundColor: `${tokens.colors.danger}15`,
              border: `1px solid ${tokens.colors.danger}`,
              borderRadius: tokens.border_radius.sm,
              color: tokens.colors.danger,
              fontSize: tokens.typography.body.default.size,
            }}
          >
            {apiError}
          </div>
        )}

        <Card>
          <form onSubmit={handleSubmit}>
            <InputField
              label="Título"
              value={title}
              onChange={setTitle}
              required
              placeholder="Nombre de la oportunidad"
              error={errors.title}
            />

            <InputField
              label="Descripción"
              value={description}
              onChange={setDescription}
              textarea
              rows={3}
              placeholder="Descripción detallada de la oportunidad..."
            />

            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: tokens.spacing.md,
              }}
            >
              <SelectDropdown
                label="Estado"
                value={status}
                onChange={(v) => setStatus(v as Status)}
                options={statusOptions}
                required
                error={errors.status}
              />
              <SelectDropdown
                label="Prioridad"
                value={priority}
                onChange={(v) => setPriority(v as Priority)}
                options={priorityOptions}
                required
                error={errors.priority}
              />
            </div>

            <div
              style={{
                display: "grid",
                gridTemplateColumns: "2fr 1fr",
                gap: tokens.spacing.md,
              }}
            >
              <InputField
                label="Valor Estimado"
                value={estimatedValue}
                onChange={setEstimatedValue}
                type="number"
                required
                placeholder="0"
                error={errors.estimatedValue}
              />
              <SelectDropdown
                label="Moneda"
                value={currency}
                onChange={(v) => setCurrency(v as Currency)}
                options={currencyOptions}
              />
            </div>

            <SelectDropdown
              label="Responsable"
              value={responsibleId}
              onChange={setResponsibleId}
              options={userOptions}
              required
              placeholder="Seleccionar responsable..."
              error={errors.responsibleId}
            />

            <InputField
              label="Próximo Seguimiento"
              value={nextFollowup}
              onChange={setNextFollowup}
              type="date"
            />

            <InputField
              label="Observaciones"
              value={observations}
              onChange={setObservations}
              textarea
              rows={3}
              placeholder="Notas adicionales..."
            />

            <div style={{ marginTop: tokens.spacing.lg, display: "flex", gap: tokens.spacing.md }}>
              <CTAButton type="submit" disabled={isLoading}>
                {isLoading ? "Guardando..." : "Guardar Oportunidad"}
              </CTAButton>
              <CTAButton onClick={() => navigate("/")} variant="secondary">
                Cancelar
              </CTAButton>
            </div>
          </form>
        </Card>
      </main>
    </div>
  );
}