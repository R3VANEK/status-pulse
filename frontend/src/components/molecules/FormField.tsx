import type { ReactNode } from "react";

type FormFieldProps = {
  label: string;
  htmlFor: string;
  required?: boolean;
  children: ReactNode;
};

export function FormField({
  label,
  htmlFor,
  required = false,
  children,
}: FormFieldProps) {
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={htmlFor} className="text-fg text-[13px] font-semibold">
        {label}
        {required && (
          <span aria-hidden="true" className="text-required">
            {" "}
            *
          </span>
        )}
      </label>
      {children}
    </div>
  );
}
