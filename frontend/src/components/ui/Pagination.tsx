import { tokens } from "../../styles/tokens";

interface PaginationProps {
  currentPage: number;
  totalPages: number;
  onPageChange: (page: number) => void;
}

export default function Pagination({
  currentPage,
  totalPages,
  onPageChange,
}: PaginationProps) {
  const pageNumbers: number[] = [];
  const maxVisible = 5;
  let start = Math.max(1, currentPage - Math.floor(maxVisible / 2));
  let end = Math.min(totalPages, start + maxVisible - 1);

  if (end - start < maxVisible - 1) {
    start = Math.max(1, end - maxVisible + 1);
  }

  for (let i = start; i <= end; i++) {
    pageNumbers.push(i);
  }

  return (
    <div
      style={{
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        gap: tokens.spacing.sm,
        marginTop: tokens.spacing.lg,
      }}
    >
      <button
        onClick={() => onPageChange(currentPage - 1)}
        disabled={currentPage === 1}
        style={{
          padding: `${tokens.spacing.sm} ${tokens.spacing.md}`,
          border: `1px solid ${tokens.colors.border}`,
          borderRadius: tokens.border_radius.sm,
          backgroundColor: tokens.colors.surface,
          color: tokens.colors.text_primary,
          cursor: currentPage === 1 ? "not-allowed" : "pointer",
          opacity: currentPage === 1 ? 0.5 : 1,
        }}
      >
        Anterior
      </button>

      {start > 1 && (
        <>
          <button
            onClick={() => onPageChange(1)}
            style={{
              padding: `${tokens.spacing.sm} ${tokens.spacing.md}`,
              border: `1px solid ${tokens.colors.border}`,
              borderRadius: tokens.border_radius.sm,
              backgroundColor: tokens.colors.surface,
              color: tokens.colors.text_primary,
              cursor: "pointer",
            }}
          >
            1
          </button>
          {start > 2 && <span>...</span>}
        </>
      )}

      {pageNumbers.map((page) => (
        <button
          key={page}
          onClick={() => onPageChange(page)}
          style={{
            padding: `${tokens.spacing.sm} ${tokens.spacing.md}`,
            border: `1px solid ${page === currentPage ? tokens.colors.primary : tokens.colors.border}`,
            borderRadius: tokens.border_radius.sm,
            backgroundColor:
              page === currentPage ? tokens.colors.primary : tokens.colors.surface,
            color:
              page === currentPage
                ? tokens.colors.text_on_primary
                : tokens.colors.text_primary,
            cursor: "pointer",
          }}
        >
          {page}
        </button>
      ))}

      {end < totalPages && (
        <>
          {end < totalPages - 1 && <span>...</span>}
          <button
            onClick={() => onPageChange(totalPages)}
            style={{
              padding: `${tokens.spacing.sm} ${tokens.spacing.md}`,
              border: `1px solid ${tokens.colors.border}`,
              borderRadius: tokens.border_radius.sm,
              backgroundColor: tokens.colors.surface,
              color: tokens.colors.text_primary,
              cursor: "pointer",
            }}
          >
            {totalPages}
          </button>
        </>
      )}

      <button
        onClick={() => onPageChange(currentPage + 1)}
        disabled={currentPage === totalPages}
        style={{
          padding: `${tokens.spacing.sm} ${tokens.spacing.md}`,
          border: `1px solid ${tokens.colors.border}`,
          borderRadius: tokens.border_radius.sm,
          backgroundColor: tokens.colors.surface,
          color: tokens.colors.text_primary,
          cursor: currentPage === totalPages ? "not-allowed" : "pointer",
          opacity: currentPage === totalPages ? 0.5 : 1,
        }}
      >
        Siguiente
      </button>
    </div>
  );
}
