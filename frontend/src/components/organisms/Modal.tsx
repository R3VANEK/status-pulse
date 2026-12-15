import { useEffect, useId, useRef, type ReactNode } from "react";

type ModalProps = {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  description?: string;
  className?: string;
  children: ReactNode;
};

export function Modal({
  isOpen,
  onClose,
  title,
  description,
  className = "",
  children,
}: ModalProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const titleId = useId();

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    if (isOpen && !dialog.open) dialog.showModal();
    if (!isOpen && dialog.open) dialog.close();
  }, [isOpen]);

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      onClose={onClose}
      onClick={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
      className={`border-line bg-surface text-fg backdrop:bg-backdrop m-auto w-[calc(100%-2rem)] max-w-147.5 rounded-2xl border p-0 ${className}`}
    >
      <div className="flex items-start justify-between gap-4 px-7 pt-6">
        <div>
          <h2 id={titleId} className="text-[22px] font-bold">
            {title}
          </h2>
          {description && (
            <p className="text-fg-muted mt-1.5 text-[13px]">{description}</p>
          )}
        </div>
        <button
          type="button"
          aria-label="Close"
          onClick={onClose}
          className="text-fg-muted hover:text-fg text-2xl leading-none"
        >
          ×
        </button>
      </div>
      {children}
    </dialog>
  );
}
