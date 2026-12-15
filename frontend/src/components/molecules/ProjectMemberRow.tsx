import removeProjectMemberIcon from "../../assets/remove-project-member.svg";
import type { ProjectMember, ProjectRole } from "../../types/projectMember";
import { MemberAvatar } from "../atoms/MemberAvatar";
import { ProjectRoleSelect } from "../atoms/ProjectRoleSelect";

type ProjectMemberRowProps = {
  member: ProjectMember;
  onRoleChange: (role: ProjectRole) => void;
  onRemove: () => void;
};

export function ProjectMemberRow({
  member,
  onRoleChange,
  onRemove,
}: ProjectMemberRowProps) {
  const canRemove = !member.isCurrentUser;

  return (
    <li className="border-line bg-surface grid grid-cols-[minmax(0,1fr)_2rem] grid-rows-[auto_auto] items-center gap-x-3 gap-y-0 rounded-[10px] border p-4 md:grid-cols-[minmax(0,45%)_180px_minmax(0,1fr)] md:grid-rows-1 md:gap-x-4 md:px-[15px] md:py-4">
      <div className="col-span-2 flex min-w-0 items-center gap-4 md:col-span-1">
        <MemberAvatar initials={member.initials} />
        <div className="min-w-0">
          <p className="text-fg truncate text-sm font-semibold">
            {member.name}
          </p>
          <p className="text-fg-muted mt-1 truncate text-xs">{member.email}</p>
        </div>
      </div>

      <div className="col-start-1 row-start-2 ml-[52px] w-[150px] md:col-start-2 md:row-start-1 md:ml-0 md:w-[180px]">
        <label className="text-fg-muted mb-1 block text-[11px] font-semibold md:sr-only">
          Rola w projekcie
        </label>
        <ProjectRoleSelect
          value={member.role}
          onChange={onRoleChange}
          className="!h-8 w-full text-xs md:!h-10"
        />
      </div>

      {canRemove && (
        <button
          type="button"
          aria-label={`Usuń ${member.name} z projektu`}
          onClick={onRemove}
          className="hover:bg-surface-muted col-start-2 row-start-2 flex size-8 items-center justify-center rounded-lg md:col-start-3 md:row-start-1 md:justify-self-end"
        >
          <img src={removeProjectMemberIcon} alt="" width={24} height={24} />
        </button>
      )}
    </li>
  );
}
