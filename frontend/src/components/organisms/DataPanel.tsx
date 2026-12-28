import { useState, type ReactNode } from "react";
import { SearchInput } from "../atoms/SearchInput";
import { FilterSelect, type FilterOption } from "../molecules/FilterSelect";
import { Pagination } from "../molecules/Pagination";

export type DataPanelFilter = {
  id: string;
  label: string;
  options: FilterOption[];
};

export type DataPanelFilterValues = Record<string, string>;

type DataPanelProps = {
  title?: string;
  subtitle?: string;
  searchLabel: string;
  searchPlaceholder: string;
  filters?: DataPanelFilter[];
  onFiltersChange?: (values: DataPanelFilterValues) => void;
  searchValue?: string;
  onSearchChange?: (value: string) => void;
  currentPage?: number;
  onPageChange?: (page: number) => void;
  shownCount: number;
  total: number;
  pageSize: number;
  children: ReactNode;
};

export function DataPanel({
  title,
  subtitle,
  searchLabel,
  searchPlaceholder,
  filters = [],
  onFiltersChange,
  searchValue = "",
  onSearchChange,
  currentPage = 1,
  onPageChange,
  shownCount,
  total,
  pageSize,
  children,
}: DataPanelProps) {
  const [filterValues, setFilterValues] = useState<DataPanelFilterValues>({});
  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  const setFilter = (id: string, value: string) => {
    const nextValues = { ...filterValues, [id]: value };
    setFilterValues(nextValues);
    onFiltersChange?.(nextValues);
  };

  return (
    <section className="rounded-card border-line bg-surface border p-6">
      {title && (
        <div className="mb-7">
          <h2 className="text-fg text-lg font-bold">{title}</h2>
          {subtitle && (
            <p className="text-fg-muted mt-1 text-[13px]">{subtitle}</p>
          )}
        </div>
      )}

      <div className="flex flex-wrap items-center gap-4">
        <SearchInput
          placeholder={searchPlaceholder}
          aria-label={searchLabel}
          value={searchValue}
          onChange={(event) => onSearchChange?.(event.currentTarget.value)}
          className="w-full max-w-112.5"
        />
        {filters.map((filter) => (
          <FilterSelect
            key={filter.id}
            label={filter.label}
            options={filter.options}
            value={filterValues[filter.id] ?? ""}
            onChange={(value) => setFilter(filter.id, value)}
            className="border-line border"
          />
        ))}
      </div>

      <div className="border-line mt-6 border-t" />

      <div className="mt-2">{children}</div>

      <div className="mt-4 flex items-center justify-between gap-4">
        <p className="text-fg-muted text-xs">
          Showing {total === 0 ? 0 : (currentPage - 1) * pageSize + 1}–
          {Math.min(total, (currentPage - 1) * pageSize + shownCount)} of{" "}
          {total}
        </p>
        <Pagination
          currentPage={currentPage}
          totalPages={totalPages}
          onPageChange={onPageChange}
        />
      </div>
    </section>
  );
}
