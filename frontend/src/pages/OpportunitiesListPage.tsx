import { useEffect, useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { tokens } from "../styles/tokens";
import Navbar from "../components/Navbar";
import Card from "../components/ui/Card";
import CTAButton from "../components/ui/CTAButton";
import FilterBar from "../components/ui/FilterBar";
import Pagination from "../components/Pagination";
import Modal from "../components/ui/Modal";
import Badge from "../components/ui/Badge";
import TableRow from "../components/TableRow";
import { useOpportunities } from "../hooks/useOpportunities";
import { useAuth } from "../hooks/useAuth";
import type { Status, Priority, UserBase, OpportunityFilter } from "../types/models";

const PAGE_SIZE = 10;

export default function OpportunitiesListPage() {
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

  const [users, setUsers] = useState<UserBase[]>([]);
  const [statusFilter, setStatusFilter] = useState<Status | "">("");
  const [priorityFilter, setPriorityFilter] = useState<Priority | "">("");
  const [responsibleFilter, setResponsibleFilter] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [currentPage, setCurrentPage] = useState(1);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [opportunityToDelete, setOpportunityToDelete] = useState<string | null>(null);

  const opportunities = data?.opportunities ?? [];
  const total = data?.total ?? 0;
  const totalPages = Math.ceil(total / PAGE_SIZE);

  useEffect(() => {
    getUsers().then(setUsers).catch(console.error);
  }, [getUsers]);

  const fetchWithFilters = useCallback(() => {
    const filter: OpportunityFilter = {
      page: currentPage,
      page_size: PAGE_SIZE,
    };
    if (statusFilter) filter.status = statusFilter;
    if (priorityFilter) filter.priority = priorityFilter;
    if (responsibleFilter) filter.responsible_id = responsibleFilter;
    if (searchQuery) filter.search = searchQuery;
    getOpportunities(filter);
  }, [currentPage, statusFilter, priorityFilter, responsibleFilter, searchQuery, getOpportunities]);

  useEffect(() => {
    fetchWithFilters();
  }, [fetchWithFilters]);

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
      fetchWithFilters();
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
      <main
        style={{
          padding: tokens.spacing.lg,
          maxWidth: "1200px",
          margin: "0 auto",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: tokens.spacing.lg,
            flexWrap: "wrap",
            gap: tokens.spacing.md,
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
          <CTAButton onClick={() => navigate("/opportunities/new")}>
            Nueva Oportunidad
          </CTAButton>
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
                fontSize: tokens.typography.body.default.size,
              }}
            >
              {error}
            </div>
          )}

          {loading ? (
            <div
              style={{
                textAlign: "center",
                padding: tokens.spacing.xl,
                color: tokens.colors.text_secondary,
              }}
            >
              Cargando...
            </div>
          ) : opportunities.length === 0 ? (
            <div
              style={{
                textAlign: "center",
                padding: tokens.spacing.xl,
                color: tokens.colors.text_secondary,
              }}
            >
              No hay oportunidades que mostrar
            </div>
          ) : (
            <>
              <div
                style={{
                  overflowX: "auto",
                }}
              >
                <table
                  style={{
                    width: "100%",
                    borderCollapse: "collapse",
                    minWidth: "600px",
                  }}
                >
                  <thead>
                    <tr
                      style={{
                        backgroundColor: tokens.colors.background,
                        borderBottom: `2px solid ${tokens.colors.border}`,
                      }}
                    >
                      <th
                        style={{
                          padding: tokens.spacing.sm,
                          textAlign: "left",
                          fontWeight: 600,
                          fontSize: tokens.typography.body.default.size,
                          color: tokens.colors.text_primary,
                        }}
                      >
                        Título
                      </th>
                      <th
                        style={{
                          padding: tokens.spacing.sm,
                          textAlign: "center",
                          fontWeight: 600,
                          fontSize: tokens.typography.body.default.size,
                          color: tokens.colors.text_primary,
                        }}
                      >
                        Estado
                      </th>
                      <th
                        style={{
                          padding: tokens.spacing.sm,
                          textAlign: "center",
                          fontWeight: 600,
                          fontSize: tokens.typography.body.default.size,
                          color: tokens.colors.text_primary,
                        }}
                      >
                        Prioridad
                      </th>
                      <th
                        style={{
                          padding: tokens.spacing.sm,
                          textAlign: "right",
                          fontWeight: 600,
                          fontSize: tokens.typography.body.default.size,
                          color: tokens.colors.text_primary,
                        }}
                      >
                        Valor
                      </th>
                      <th
                        style={{
                          padding: tokens.spacing.sm,
                          textAlign: "left",
                          fontWeight: 600,
                          fontSize: tokens.typography.body.default.size,
                          color: tokens.colors.text_primary,
                        }}
                      >
                        Responsable
                      </th>
                      <th
                        style={{
                          padding: tokens.spacing.sm,
                          textAlign: "left",
                          fontWeight: 600,
                          fontSize: tokens.typography.body.default.size,
                          color: tokens.colors.text_primary,
                        }}
                      >
                        Acciones
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {opportunities.map((opp, index) => (
                      <TableRow
                        key={opp.id}
                        opportunity={opp}
                        responsible={getUserById(opp.responsible_id)}
                        onView={(id) => navigate(`/opportunities/${id}`)}
                        onEdit={(id) => navigate(`/opportunities/${id}/edit`)}
                        onDelete={openDeleteModal}
                      />
                    ))}
                  </tbody>
                </table>
              </div>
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
        <p
          style={{
            margin: 0,
            color: tokens.colors.text_primary,
            fontSize: tokens.typography.body.default.size,
          }}
        >
          ¿Está seguro de que desea eliminar esta oportunidad? Esta acción no se
          puede deshacer.
        </p>
      </Modal>
    </div>
  );
}