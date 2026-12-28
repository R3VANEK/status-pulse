import type { ProjectFile } from "../../types/project";
import { formatFileSize } from "../../utils/format";
import { API_BASE_URL } from "../../api/consts";

type FileItemProps = {
  file: ProjectFile;
  projectId: string;
};

export function FileItem({ file, projectId }: FileItemProps) {
  return (
    <li className="flex items-start justify-between gap-3">
      <div className="min-w-0">
        <p className="text-fg truncate text-sm font-semibold">{file.name}</p>
        <p className="text-fg-muted mt-1.5 text-xs">
          {formatFileSize(file.sizeBytes)} ·{" "}
          <a
            href={`${API_BASE_URL}/projects/${projectId}/attachments/${file.id}`}
            className="hover:text-primary"
          >
            Download
          </a>
        </p>
      </div>
      <button
        type="button"
        aria-label={`Delete ${file.name}`}
        className="text-fg-muted hover:bg-surface-muted hover:text-danger flex size-8 shrink-0 items-center justify-center rounded-lg"
      >
        <svg
          aria-hidden="true"
          viewBox="0 0 20 20"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          className="size-4.5"
        >
          <path
            d="M4 6h12M8 6V4.5A1.5 1.5 0 0 1 9.5 3h1A1.5 1.5 0 0 1 12 4.5V6m-6.5 0 .7 9.1A1.5 1.5 0 0 0 7.7 16.5h4.6a1.5 1.5 0 0 0 1.5-1.4L14.5 6"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </button>
    </li>
  );
}
