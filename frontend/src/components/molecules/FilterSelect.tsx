import { useId, useState } from "react";

export type FilterOption = {
  value: string;
  label: string;
};

type FilterSelectProps = {
  label: string;
  options: FilterOption[];
  value: string;
  onChange: (value: string) => void;
  className?: string;
};

export function FilterSelect({
  label,
  options,
  value,
  onChange,
  className = "",
}: FilterSelectProps) {
  const [isOpen, setIsOpen] = useState(false);
  const listId = useId();

  const allOptions = [{ value: "", label: "All" }, ...options];
  const selectedLabel =
    allOptions.find((option) => option.value === value)?.label ?? "All";

  const choose = (nextValue: string) => {
    onChange(nextValue);
    setIsOpen(false);
  };

  return (
    <div
      className="relative"
      onKeyDown={(event) => {
        if (event.key === "Escape") setIsOpen(false);
      }}
    >
      <button
        type="button"
        aria-haspopup="listbox"
        aria-expanded={isOpen}
        aria-controls={listId}
        onClick={() => setIsOpen((open) => !open)}
        className={`rounded-control text-fg-muted hover:bg-surface-muted flex h-10.5 items-center gap-2 px-3 text-xs ${className}`}
      >
        <span>
          {label}: <span className="text-fg">{selectedLabel}</span>
        </span>
        <svg
          aria-hidden="true"
          viewBox="0 0 20 20"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.8"
          className={`size-3.5 transition-transform ${isOpen ? "rotate-180" : ""}`}
        >
          <path d="m5 8 5 5 5-5" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </button>

      {isOpen && (
        <>
          <div
            className="fixed inset-0 z-10"
            onClick={() => setIsOpen(false)}
          />
          <ul
            id={listId}
            role="listbox"
            aria-label={label}
            className="border-line bg-surface-raised absolute right-0 z-20 mt-1 min-w-40 rounded-lg border py-1 shadow-lg"
          >
            {allOptions.map((option) => {
              const isSelected = option.value === value;

              return (
                <li
                  key={option.value || "all"}
                  role="option"
                  aria-selected={isSelected}
                >
                  <button
                    type="button"
                    onClick={() => choose(option.value)}
                    className={`hover:bg-primary-soft flex w-full items-center justify-between gap-4 px-3 py-2 text-left text-sm ${
                      isSelected ? "text-primary font-semibold" : "text-fg"
                    }`}
                  >
                    {option.label}
                    {isSelected && (
                      <svg
                        aria-hidden="true"
                        viewBox="0 0 20 20"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2"
                        className="size-4"
                      >
                        <path
                          d="m4.5 10.5 3.5 3.5 7.5-8"
                          strokeLinecap="round"
                          strokeLinejoin="round"
                        />
                      </svg>
                    )}
                  </button>
                </li>
              );
            })}
          </ul>
        </>
      )}
    </div>
  );
}
