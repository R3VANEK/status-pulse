import type { SelectHTMLAttributes } from "react";

type SelectProps = SelectHTMLAttributes<HTMLSelectElement>;

export function Select({ className = "", ...props }: SelectProps) {
  return (
    <select
      className={`select-chevron border-line bg-surface text-fg focus:outline-primary h-10.5 w-full appearance-none rounded-lg border px-3 pr-9 text-[13px] focus:outline-2 ${className}`}
      {...props}
    />
  );
}
