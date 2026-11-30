import type { InputHTMLAttributes } from "react";

type TextInputProps = InputHTMLAttributes<HTMLInputElement>;

export function TextInput({ className = "", ...props }: TextInputProps) {
  return (
    <input
      className={`border-line bg-surface text-fg placeholder:text-fg-muted focus:outline-primary h-10.5 w-full rounded-lg border px-3 text-[13px] focus:outline-2 ${className}`}
      {...props}
    />
  );
}
