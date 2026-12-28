type PaginationProps = {
  currentPage: number;
  totalPages: number;
  onPageChange?: (page: number) => void;
};

const BASE_CLASS =
  "flex size-8 items-center justify-center rounded-control text-[13px]";

export function Pagination({
  currentPage,
  totalPages,
  onPageChange,
}: PaginationProps) {
  const pages = Array.from({ length: totalPages }, (_, index) => index + 1);

  return (
    <nav aria-label="Pagination" className="flex items-center gap-1">
      <button
        type="button"
        aria-label="Previous page"
        disabled={currentPage === 1}
        onClick={() => onPageChange?.(currentPage - 1)}
        className={`${BASE_CLASS} text-fg-muted hover:bg-surface-muted disabled:opacity-40`}
      >
        ‹
      </button>
      {pages.map((page) => (
        <button
          key={page}
          type="button"
          aria-current={page === currentPage ? "page" : undefined}
          onClick={() => onPageChange?.(page)}
          className={`${BASE_CLASS} ${
            page === currentPage
              ? "text-fg font-semibold"
              : "text-fg-muted hover:text-fg"
          }`}
        >
          {page}
        </button>
      ))}
      <button
        type="button"
        aria-label="Next page"
        disabled={currentPage === totalPages}
        onClick={() => onPageChange?.(currentPage + 1)}
        className={`${BASE_CLASS} text-fg-muted hover:bg-surface-muted disabled:opacity-40`}
      >
        ›
      </button>
    </nav>
  );
}
