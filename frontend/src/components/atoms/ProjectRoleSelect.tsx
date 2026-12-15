import { Select } from "./Select";
import {
  PROJECT_ROLE_LABELS,
  type ProjectRole,
} from "../../types/projectMember";

type ProjectRoleSelectProps = {
  value: ProjectRole;
  onChange: (value: ProjectRole) => void;
  className?: string;
};

export function ProjectRoleSelect({
  value,
  onChange,
  className = "",
}: ProjectRoleSelectProps) {
  return (
    <Select
      aria-label="Rola w projekcie"
      value={value}
      onChange={(event) => onChange(event.target.value as ProjectRole)}
      className={`h-10 rounded-lg border-[#e7e8f0] text-xs ${className}`}
    >
      {Object.entries(PROJECT_ROLE_LABELS).map(([role, label]) => (
        <option key={role} value={role}>
          {label}
        </option>
      ))}
    </Select>
  );
}
