import { PROJECT_STATUS_LABELS, type Project } from "../../types/project";
import { ProjectRow } from "../molecules/ProjectRow";
import { DataPanel } from "./DataPanel";

const PAGE_SIZE = 4;

const COLUMNS = ["Project", "Status", "Team", "Tasks"];

const STATUS_OPTIONS = Object.entries(PROJECT_STATUS_LABELS).map(
  ([value, label]) => ({ value, label }),
);

type ProjectsTableProps = {
  projects: Project[];
  total: number;
};

export function ProjectsTable({ projects, total }: ProjectsTableProps) {
  return (
    <DataPanel
      title="All projects"
      subtitle={`${total} ${total === 1 ? "project" : "projects"}`}
      searchLabel="Search projects"
      searchPlaceholder="Search projects…"
      filters={[{ id: "status", label: "Status", options: STATUS_OPTIONS }]}
      shownCount={projects.length}
      total={total}
      pageSize={PAGE_SIZE}
    >
      <table className="w-full border-separate border-spacing-y-2.5">
        <thead>
          <tr>
            {COLUMNS.map((column, index) => (
              <th
                key={column}
                scope="col"
                className={`text-fg-muted px-4 py-2 text-left text-[11px] font-semibold tracking-wide uppercase ${index === 0 ? "pl-2" : ""}`}
              >
                {column}
              </th>
            ))}
            <th scope="col" className="w-12">
              <span className="sr-only">Actions</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {projects.map((project) => (
            <ProjectRow key={project.id} project={project} />
          ))}
        </tbody>
      </table>
    </DataPanel>
  );
}
