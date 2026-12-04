import type { TextareaHTMLAttributes } from "react";

type TextAreaProps = TextareaHTMLAttributes<HTMLTextAreaElement>;

export function TextArea({ className = "", ...props }: TextAreaProps) {
  return (
    <textarea
      className={`border-line bg-surface text-fg placeholder:text-fg-muted focus:outline-primary min-h-20.5 w-full resize-y rounded-lg border px-3 py-3 text-[13px] focus:outline-2 ${className}`}
      {...props}
    />
  );
}
