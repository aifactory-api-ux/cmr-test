import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { tokens } from "../styles/tokens";
import Navbar from "../components/Navbar";
import Card from "../components/ui/Card";
import CTAButton from "../components/ui/CTAButton";
import FilterBar from "../components/ui/FilterBar";
import Pagination from "../components/ui/Pagination";
import Modal from "../components/ui/Modal";
import Badge from "../components/ui/Badge";
import { useOpportunities } from "../hooks/useOpportunities";
import { useAuth } from "../hooks/useAuth";
import type { Status, Priority, UserBase } from "../types/models";

export default function ListaOportunidades() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const {
    data,
    loading,
    error,
    getOpportunities,
    deleteOpportunity,
    getUsers,
  } = useOpportunities();

  const opportunities = data?.opportunities ?? [];
  const total = data?.total ?? 0;
  const pageSize = data?.page_size ?? 10;
  const isLoading = loading;

  const [users, setUsers] = useState<UserBase[]>([]);
  const [statusFilter, setStatusFilter] = useState<Status | "">("");
  const [priorityFilter, setPriorityFilter] = useState<Priority | "">("");
  const [responsibleFilter, setResponsibleFilter] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [currentPage, setCurrentPage] = useState(1);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [opportunityToDelete, setOpportunityToDelete] = useState<string | null>(null);


  useEffect(() => {
    getUsers().then(setUsers).catch(console.error);
  }, []);

  useEffect(() => {
    const filter: {
      status?: Status;
      priority?: Priority;
      responsible_id?: string;
      search?: string;
      page: number;
      page_size: number;
    } = {
      page: currentPage,
      page_size: pageSize,
    };
    if (statusFilter) filter.status = statusFilter;
    if (priorityFilter) filter.priority = priorityFilter;
    if (responsibleFilter) filter.responsible_id = responsibleFilter;
    if (searchQuery) filter.search = searchQuery;
    getOpportunities(filter);
  }, [currentPage, statusFilter, priorityFilter, responsibleFilter, searchQuery]);

  const clearFilters = () => {
    setStatusFilter("");
    setPriorityFilter("");
    setResponsibleFilter("");
    setSearchQuery("");
    setCurrentPage(1);
  };

  const handleDelete = async () => {
    if (!opportunityToDelete) return;
    try {
      await deleteOpportunity(opportunityToDelete);
      setDeleteModalOpen(false);
      setOpportunityToDelete(null);
      getOpportunities();
    } catch (err) {
      console.error("Failed to delete opportunity", err);
    }
  };

  const openDeleteModal = (id: string) => {
    setOpportunityToDelete(id);
    setDeleteModalOpen(true);
  };

  const getUserById = (id: string) => users.find((u) => u.id === id);

  const formatCurrency = (value: number, currency: string) => {
    return `${currency} ${value.toLocaleString()}`;
  };

  const totalPages = Math.ceil(total / pageSize);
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

  return (
    <div
      style={{
        minHeight: "100vh",
        backgroundColor: tokens.colors.background,
        fontFamily: tokens.typography.font_family,
      }}
    >
      <Navbar user={user} />
      <main style={{ padding: tokens.spacing.lg, maxWidth: "1200px", margin: "0 auto" }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: tokens.spacing.lg,
          }}
        >
          <h1
            style={{
              fontSize: tokens.typography.headings.h1.size,
              fontWeight: tokens.typography.headings.h1.weight,
              color: tokens.colors.text_primary,
              margin: 0,
            }}
          >
            Oportunidades
          </h1>
          <div style={{ display: "flex", gap: tokens.spacing.sm }}>
            <CTAButton onClick={() => navigate("/opportunities/new")}>
              Nueva Oportunidad
            </CTAButton>
          </div>
        </div>

        <Card>
          <FilterBar
            statusFilter={statusFilter}
            priorityFilter={priorityFilter}
            responsibleFilter={responsibleFilter}
            searchQuery={searchQuery}
            onStatusChange={(v) => {
              setStatusFilter(v);
              setCurrentPage(1);
            }}
            onPriorityChange={(v) => {
              setPriorityFilter(v);
              setCurrentPage(1);
            }}
            onResponsibleChange={(v) => {
              setResponsibleFilter(v);
              setCurrentPage(1);
            }}
            onSearchChange={(v) => {
              setSearchQuery(v);
              setCurrentPage(1);
            }}
            onClearFilters={clearFilters}
            users={users}
          />

          {error && (
            <div
              style={{
                marginBottom: tokens.spacing.md,
                padding: tokens.spacing.sm,
                backgroundColor: `${tokens.colors.danger}20`,
                border: `1px solid ${tokens.colors.danger}`,
                borderRadius: tokens.border_radius.sm,
                color: tokens.colors.danger,
              }}
            >
              {error}
            </div>
          )}

          {isLoading ? (
            <div style={{ textAlign: "center", padding: tokens.spacing.xl }}>
              Cargando...
            </div>
          ) : opportunities.length === 0 ? (
            <div style={{ textAlign: "center", padding: tokens.spacing.xl, color: tokens.colors.text_secondary }}>
              No hay oportunidades que mostrar
            </div>
          ) : (
            <>
              <table style={{ width: "100%", borderCollapse: "collapse" }}>
                <thead>
                  <tr
                    style={{
                      backgroundColor: tokens.colors.background,
                      borderBottom: `2px solid ${tokens.colors.border}`,
                    }}
                  >
                    <th style={{ padding: tokens.spacing.sm, textAlign: "left", fontWeight: 600 }}>
                      Título
                    </th>
                    <th style={{ padding: tokens.spacing.sm, textAlign: "center", fontWeight: 600 }}>
                      Estado
                    </th>
                    <th style={{ padding: tokens.spacing.sm, textAlign: "center", fontWeight: 600 }}>
                      Prioridad
                    </th>
                    <th style={{ padding: tokens.spacing.sm, textAlign: "right", fontWeight: 600 }}>
                      Valor
                    </th>
                    <th style={{ padding: tokens.spacing.sm, textAlign: "left", fontWeight: 600 }}>
                      Responsable
                    </th>
                    <th style={{ padding: tokens.spacing.sm, textAlign: "left", fontWeight: 600 }}>
                      Acciones
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {opportunities.map((opp, index) => (
                    <tr
                      key={opp.id}
                      style={{
                        backgroundColor: index % 2 === 0 ? tokens.colors.surface : tokens.colors.background,
                        borderBottom: `1px solid ${tokens.colors.border}`,
                      }}
                    >
                      <td style={{ padding: tokens.spacing.sm }}>
                        <Link
                          to={`/opportunities/${opp.id}`}
                          style={{
                            color: tokens.colors.secondary,
                            textDecoration: "none",
                            fontWeight: 500,
                          }}
                        >
                          {opp.title}
                        </Link>
                      </td>
                      <td style={{ padding: tokens.spacing.sm, textAlign: "center" }}>
                        <Badge
                          label={opp.status.replace("_", " ")}
                          variant={statusVariantMap[opp.status] || "default"}
                        />
                      </td>
                      <td style={{ padding: tokens.spacing.sm, textAlign: "center" }}>
                        <Badge
                          label={opp.priority}
                          variant={priorityVariantMap[opp.priority] || "default"}
                        />
                      </td>
                      <td
                        style={{
                          padding: tokens.spacing.sm,
                          textAlign: "right",
                          fontVariantNumeric: "tabular-nums",
                        }}
                      >
                        {formatCurrency(opp.estimated_value, opp.currency)}
                      </td>
                      <td style={{ padding: tokens.spacing.sm }}>
                        {getUserById(opp.responsible_id)?.name || "-"}
                      </td>
                      <td style={{ padding: tokens.spacing.sm }}>
                        <div style={{ display: "flex", gap: tokens.spacing.xs }}>
                          <CTAButton onClick={() => navigate(`/opportunities/${opp.id}/edit`)} variant="secondary">
                            Editar
                          </CTAButton>
                          <CTAButton onClick={() => openDeleteModal(opp.id)} variant="danger">
                            Eliminar
                          </CTAButton>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {totalPages > 1 && (
                <Pagination
                  currentPage={currentPage}
                  totalPages={totalPages}
                  onPageChange={setCurrentPage}
                />
              )}
            </>
          )}
        </Card>
      </main>

      <Modal
        isOpen={deleteModalOpen}
        onClose={() => setDeleteModalOpen(false)}
        title="Confirmar Eliminación"
        onConfirm={handleDelete}
        confirmLabel="Eliminar"
        showCancel
      >
        <p>¿Está seguro de que desea eliminar esta oportunidad? Esta acción no se puede deshacer.</p>
      </Modal>
    </div>
  );
}
