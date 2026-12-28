import type { ProjectFile } from "../../types/project";
import { FileItem } from "../molecules/FileItem";

type ProjectFilesSectionProps = {
  files: ProjectFile[];
  projectId: string;
};

export function ProjectFilesSection({
  files,
  projectId,
}: ProjectFilesSectionProps) {
  return (
    <section>
      <h2 className="text-fg text-lg font-bold">Project files</h2>

      <div className="rounded-card border-line bg-surface mt-4 border p-6">
        <ul className="flex flex-col gap-5">
          {files.map((file) => (
            <FileItem key={file.id} file={file} projectId={projectId} />
          ))}
        </ul>

        <div className="border-line mt-5 border-t pt-6">
          <button
            type="button"
            className="text-primary text-sm font-semibold hover:underline"
          >
            + Add file
          </button>
        </div>
      </div>
    </section>
  );
}
