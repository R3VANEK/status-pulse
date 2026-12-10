import type { ProjectFile } from "../../types/project";
import { formatFileSize } from "../../utils/format";

type FileItemProps = {
  file: ProjectFile;
};

export function FileItem({ file }: FileItemProps) {
  return (
    <li>
      <p className="text-fg text-sm font-semibold">{file.name}</p>
      <p className="text-fg-muted mt-1.5 text-xs">
        {formatFileSize(file.sizeBytes)} ·{" "}
        <button type="button" className="hover:text-primary">
          Download
        </button>
      </p>
    </li>
  );
}
