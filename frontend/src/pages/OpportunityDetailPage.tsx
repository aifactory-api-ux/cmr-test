import { useState, useEffect, useCallback } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { tokens } from "../styles/tokens";
import Navbar from "../components/Navbar";
import Card from "../components/ui/Card";
import Badge from "../components/ui/Badge";
import CTAButton from "../components/ui/CTAButton";
import Breadcrumb from "../components/ui/Breadcrumb";
import Tabs from "../components/ui/Tabs";
import { useOpportunity } from "../hooks/useOpportunity";
import { useUsers } from "../hooks/useUsers";
import { useAI } from "../hooks/useAI";
import { useAuth } from "../hooks/useAuth";
import type { UserBase, AISummaryBase, OpportunityBase } from "../types/models";

export default function OpportunityDetailPage() {
  const { user } = useAuth();
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data, loading, error, getOpportunity } = useOpportunity();
  const { data: users, getUsers } = useUsers();
  const { getAISummary } = useAI();

  const [opportunity, setOpportunity] = useState<OpportunityBase | null>(null);
  const [responsible, setResponsible] = useState<UserBase | null>(null);
  const [aiSummary, setAiSummary] = useState<AISummaryBase | null>(null);
  const [initialLoading, setInitialLoading] = useState(true);
  const [fetchError, setFetchError] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    if (!id) return;
    setInitialLoading(true);
    setFetchError(null);
    try {
      const opp = await getOpportunity(id);
      setOpportunity(opp);
      await getUsers();
      try {
        const summary = await getAISummary(id);
        setAiSummary(summary);
      } catch {
        setAiSummary(null);
      }
    } catch (err) {
      setFetchError(err instanceof Error ? err.message : "Error al cargar la oportunidad");
    } finally {
      setInitialLoading(false);
    }
  }, [id, getOpportunity, getUsers, getAISummary]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    if (opportunity && users) {
      const found = users.find((u) => u.id === opportunity.responsible_id) || null;
      setResponsible(found);
    }
  }, [opportunity, users]);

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
    return new Date(dateStr).toLocaleDateString("es-CL", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  };

  if (initialLoading || loading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          backgroundColor: tokens.colors.background,
          fontFamily: tokens.typography.font_family,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <span style={{ color: tokens.colors.text_secondary }}>Cargando...</span>
      </div>
    );
  }

  const displayError = fetchError || error;
  if (displayError || !opportunity) {
    return (
      <div
        style={{
          minHeight: "100vh",
          backgroundColor: tokens.colors.background,
          fontFamily: tokens.typography.font_family,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          flexDirection: "column",
          gap: tokens.spacing.md,
        }}
      >
        <span style={{ color: tokens.colors.danger }}>{displayError || "Oportunidad no encontrada"}</span>
        <CTAButton onClick={() => navigate("/")}>Volver a Oportunidades</CTAButton>
      </div>
    );
  }

  const detailTab = (
    <div style={{ display: "grid", gap: tokens.spacing.lg }}>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: tokens.spacing.md,
        }}
      >
        <div>
          <h3
            style={{
              fontSize: tokens.typography.headings.h4.size,
              fontWeight: tokens.typography.headings.h4.weight,
              marginBottom: tokens.spacing.sm,
              color: tokens.colors.text_secondary,
            }}
          >
            Estado
          </h3>
          <Badge
            label={opportunity.status.replace("_", " ")}
            variant={statusVariantMap[opportunity.status] || "default"}
          />
        </div>
        <div>
          <h3
            style={{
              fontSize: tokens.typography.headings.h4.size,
              fontWeight: tokens.typography.headings.h4.weight,
              marginBottom: tokens.spacing.sm,
              color: tokens.colors.text_secondary,
            }}
          >
            Prioridad
          </h3>
          <Badge
            label={opportunity.priority}
            variant={priorityVariantMap[opportunity.priority] || "default"}
          />
        </div>
        <div>
          <h3
            style={{
              fontSize: tokens.typography.headings.h4.size,
              fontWeight: tokens.typography.headings.h4.weight,
              marginBottom: tokens.spacing.sm,
              color: tokens.colors.text_secondary,
            }}
          >
            Valor Estimado
          </h3>
          <p
            style={{
              fontSize: tokens.typography.body.large.size,
              fontWeight: 600,
              color: tokens.colors.text_primary,
            }}
          >
            {formatCurrency(opportunity.estimated_value, opportunity.currency)}
          </p>
        </div>
        <div>
          <h3
            style={{
              fontSize: tokens.typography.headings.h4.size,
              fontWeight: tokens.typography.headings.h4.weight,
              marginBottom: tokens.spacing.sm,
              color: tokens.colors.text_secondary,
            }}
          >
            Responsable
          </h3>
          <p style={{ fontSize: tokens.typography.body.large.size, color: tokens.colors.text_primary }}>
            {responsible?.name || "-"}
          </p>
        </div>
        <div>
          <h3
            style={{
              fontSize: tokens.typography.headings.h4.size,
              fontWeight: tokens.typography.headings.h4.weight,
              marginBottom: tokens.spacing.sm,
              color: tokens.colors.text_secondary,
            }}
          >
            Próximo Seguimiento
          </h3>
          <p style={{ fontSize: tokens.typography.body.large.size, color: tokens.colors.text_primary }}>
            {formatDate(opportunity.next_followup)}
          </p>
        </div>
        <div>
          <h3
            style={{
              fontSize: tokens.typography.headings.h4.size,
              fontWeight: tokens.typography.headings.h4.weight,
              marginBottom: tokens.spacing.sm,
              color: tokens.colors.text_secondary,
            }}
          >
            Fecha de Creación
          </h3>
          <p style={{ fontSize: tokens.typography.body.large.size, color: tokens.colors.text_primary }}>
            {formatDate(opportunity.created_at)}
          </p>
        </div>
      </div>

      {opportunity.description && (
        <div>
          <h3
            style={{
              fontSize: tokens.typography.headings.h4.size,
              fontWeight: tokens.typography.headings.h4.weight,
              marginBottom: tokens.spacing.sm,
              color: tokens.colors.text_secondary,
            }}
          >
            Descripción
          </h3>
          <p style={{ fontSize: tokens.typography.body.default.size, lineHeight: 1.6, color: tokens.colors.text_primary }}>
            {opportunity.description}
          </p>
        </div>
      )}

      {opportunity.observations && (
        <div>
          <h3
            style={{
              fontSize: tokens.typography.headings.h4.size,
              fontWeight: tokens.typography.headings.h4.weight,
              marginBottom: tokens.spacing.sm,
              color: tokens.colors.text_secondary,
            }}
          >
            Observaciones
          </h3>
          <p style={{ fontSize: tokens.typography.body.default.size, lineHeight: 1.6, color: tokens.colors.text_primary }}>
            {opportunity.observations}
          </p>
        </div>
      )}
    </div>
  );

  const aiSummaryTab = (
    <div>
      {aiSummary ? (
        <div style={{ display: "grid", gap: tokens.spacing.lg }}>
          <div>
            <h3
              style={{
                fontSize: tokens.typography.headings.h4.size,
                fontWeight: tokens.typography.headings.h4.weight,
                marginBottom: tokens.spacing.sm,
                color: tokens.colors.text_secondary,
              }}
            >
              Resumen IA
            </h3>
            <p style={{ fontSize: tokens.typography.body.default.size, lineHeight: 1.6, color: tokens.colors.text_primary }}>
              {aiSummary.summary}
            </p>
          </div>
          <div>
            <h3
              style={{
                fontSize: tokens.typography.headings.h4.size,
                fontWeight: tokens.typography.headings.h4.weight,
                marginBottom: tokens.spacing.sm,
                color: tokens.colors.text_secondary,
              }}
            >
              Recomendación de Prioridad
            </h3>
            <Badge
              label={aiSummary.priority_recommendation}
              variant={
                aiSummary.priority_recommendation === "alta"
                  ? "danger"
                  : aiSummary.priority_recommendation === "media"
                  ? "warning"
                  : "success"
              }
            />
          </div>
          <div>
            <p style={{ fontSize: tokens.typography.caption.size, color: tokens.colors.text_secondary }}>
              Generado el {formatDate(aiSummary.created_at)}
            </p>
          </div>
        </div>
      ) : (
        <div
          style={{
            textAlign: "center",
            padding: tokens.spacing.xl,
            color: tokens.colors.text_secondary,
          }}
        >
          No hay resumen de IA disponible para esta oportunidad.
        </div>
      )}
    </div>
  );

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
          padding: tokens.spacing.md,
          maxWidth: "600px",
          margin: "0 auto",
        }}
      >
        <Breadcrumb
          items={[
            { label: "Oportunidades", path: "/" },
            { label: opportunity.title },
          ]}
        />

        <div
          style={{
            display: "flex",
            flexDirection: "column",
            gap: tokens.spacing.lg,
            marginTop: tokens.spacing.lg,
            marginBottom: tokens.spacing.lg,
          }}
        >
          <div>
            <h1
              style={{
                fontSize: tokens.typography.headings.h2.size,
                fontWeight: tokens.typography.headings.h2.weight,
                lineHeight: tokens.typography.headings.h2.line_height,
                color: tokens.colors.text_primary,
                margin: 0,
              }}
            >
              {opportunity.title}
            </h1>
          </div>
          <div>
            <CTAButton onClick={() => navigate(`/opportunities/${id}/edit`)} variant="secondary">
              Editar
            </CTAButton>
          </div>
        </div>

        <Card>{detailTab}</Card>

        <div style={{ marginTop: tokens.spacing.lg }}>
          <Card>{aiSummaryTab}</Card>
        </div>
      </main>
    </div>
  );
}