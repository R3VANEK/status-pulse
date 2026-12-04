import type { SelectHTMLAttributes } from "react";

type SelectProps = SelectHTMLAttributes<HTMLSelectElement>;

export function Select({ className = "", ...props }: SelectProps) {
  return (
    <select
      className={`border-line bg-surface text-fg focus:outline-primary h-10.5 w-full rounded-lg border px-3 text-[13px] focus:outline-2 ${className}`}
      {...props}
    />
  );
}
