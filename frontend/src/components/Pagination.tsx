import { tokens } from '../styles/tokens';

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
  const getPages = (): (number | '...')[] => {
    const pages: (number | '...')[] = [];
    if (totalPages <= 7) {
      for (let i = 1; i <= totalPages; i++) {
        pages.push(i);
      }
    } else {
      pages.push(1);
      if (currentPage > 3) {
        pages.push('...');
      }
      const start = Math.max(2, currentPage - 1);
      const end = Math.min(totalPages - 1, currentPage + 1);
      for (let i = start; i <= end; i++) {
        pages.push(i);
      }
      if (currentPage < totalPages - 2) {
        pages.push('...');
      }
      pages.push(totalPages);
    }
    return pages;
  };

  const pages = getPages();

  return (
    <div
      style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        gap: tokens.spacing.sm,
        padding: `${tokens.spacing.lg} 0`,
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
          fontSize: tokens.typography.label.size,
          fontWeight: 500,
          cursor: currentPage === 1 ? 'not-allowed' : 'pointer',
          opacity: currentPage === 1 ? 0.5 : 1,
          transition: `all ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
        }}
        onMouseEnter={(e) => {
          if (currentPage !== 1) {
            e.currentTarget.style.backgroundColor = tokens.colors.background;
          }
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.backgroundColor = tokens.colors.surface;
        }}
      >
        Anterior
      </button>

      {pages.map((page, index) =>
        page === '...' ? (
          <span
            key={`ellipsis-${index}`}
            style={{
              padding: `${tokens.spacing.sm} ${tokens.spacing.xs}`,
              color: tokens.colors.text_secondary,
              fontSize: tokens.typography.label.size,
            }}
          >
            ...
          </span>
        ) : (
          <button
            key={page}
            onClick={() => onPageChange(page)}
            style={{
              minWidth: '36px',
              padding: `${tokens.spacing.sm} ${tokens.spacing.md}`,
              border: `1px solid ${
                page === currentPage ? tokens.colors.primary : tokens.colors.border
              }`,
              borderRadius: tokens.border_radius.sm,
              backgroundColor:
                page === currentPage ? tokens.colors.primary : tokens.colors.surface,
              color:
                page === currentPage ? tokens.colors.text_on_primary : tokens.colors.text_primary,
              fontSize: tokens.typography.label.size,
              fontWeight: page === currentPage ? 600 : 500,
              cursor: 'pointer',
              transition: `all ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
            }}
            onMouseEnter={(e) => {
              if (page !== currentPage) {
                e.currentTarget.style.backgroundColor = tokens.colors.background;
              }
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.backgroundColor =
                page === currentPage ? tokens.colors.primary : tokens.colors.surface;
            }}
          >
            {page}
          </button>
        )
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
          fontSize: tokens.typography.label.size,
          fontWeight: 500,
          cursor: currentPage === totalPages ? 'not-allowed' : 'pointer',
          opacity: currentPage === totalPages ? 0.5 : 1,
          transition: `all ${tokens.motion.duration_fast} ${tokens.motion.easing}`,
        }}
        onMouseEnter={(e) => {
          if (currentPage !== totalPages) {
            e.currentTarget.style.backgroundColor = tokens.colors.background;
          }
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.backgroundColor = tokens.colors.surface;
        }}
      >
        Siguiente
      </button>
    </div>
  );
}