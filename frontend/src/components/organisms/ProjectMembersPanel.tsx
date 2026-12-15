import { useState } from "react";
import { Button } from "../atoms/Button";
import { SearchInput } from "../atoms/SearchInput";
import { ProjectMemberRow } from "../molecules/ProjectMemberRow";
import { MOCK_PROJECT_MEMBERS } from "../../mocks/projectMembers";
import type { Project } from "../../types/project";
import type { ProjectMember, ProjectRole } from "../../types/projectMember";
import { InviteProjectMemberModal } from "./InviteProjectMemberModal";

type ProjectMembersPanelProps = {
  project: Project;
};

function memberNameFromEmail(email: string): string {
  return email
    .split("@")[0]
    .split(/[._-]/)
    .filter(Boolean)
    .map((part) => part[0].toUpperCase() + part.slice(1))
    .join(" ");
}

function initialsForName(name: string): string {
  return name
    .split(" ")
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? "")
    .join("");
}

function memberCountWord(count: number): string {
  if (count === 1) return "osoba";

  const lastDigit = count % 10;
  const lastTwoDigits = count % 100;
  if (
    lastDigit >= 2 &&
    lastDigit <= 4 &&
    (lastTwoDigits < 12 || lastTwoDigits > 14)
  ) {
    return "osoby";
  }
  return "osób";
}

export function ProjectMembersPanel({ project }: ProjectMembersPanelProps) {
  const [members, setMembers] = useState(MOCK_PROJECT_MEMBERS);
  const [search, setSearch] = useState("");
  const [isInviteOpen, setIsInviteOpen] = useState(false);

  const filteredMembers = members.filter((member) =>
    `${member.name} ${member.email}`
      .toLowerCase()
      .includes(search.toLowerCase()),
  );
  const memberCountLabel = memberCountWord(members.length);

  const changeRole = (memberId: string, role: ProjectRole) => {
    setMembers((current) =>
      current.map((member) =>
        member.id === memberId ? { ...member, role } : member,
      ),
    );
  };

  const removeMember = (memberId: string) => {
    setMembers((current) => current.filter((member) => member.id !== memberId));
  };

  const inviteMember = (email: string, role: ProjectRole) => {
    const name = memberNameFromEmail(email);
    const newMember: ProjectMember = {
      id: `${email}-${Date.now()}`,
      name,
      email,
      initials: initialsForName(name),
      role,
      isCurrentUser: false,
    };
    setMembers((current) => [...current, newMember]);
    setIsInviteOpen(false);
  };

  return (
    <>
      <main className="mx-auto flex w-full max-w-6xl flex-col gap-6 px-5 py-6 md:px-8 md:py-8">
        <header className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <h1 className="text-fg text-[28px] font-bold md:hidden">
              Członkowie
            </h1>
            <h1 className="text-fg hidden text-2xl font-bold md:block md:text-[28px]">
              Członkowie projektu
            </h1>
            <p className="text-fg-muted mt-2 text-[13px] md:hidden">
              {project.code} / Zespół projektu
            </p>
            <p className="text-fg-muted mt-2 hidden text-[13px] md:block">
              <span className="text-primary">Projekty</span>
              {`  /  ${project.code}  /  Członkowie`}
            </p>
          </div>
          <Button
            className="w-fit shrink-0 md:w-auto"
            onClick={() => setIsInviteOpen(true)}
          >
            + Dodaj osobę
          </Button>
        </header>

        <section className="rounded-card border-line md:bg-surface border-0 bg-transparent p-0 md:border md:p-6">
          <h2 className="text-fg hidden text-lg font-semibold md:block">
            Zespół projektu
          </h2>
          <p className="text-fg-muted text-[13px] md:mt-1">
            <span className="md:hidden">
              {members.length} {memberCountLabel} · Rola i uprawnienia
            </span>
            <span className="hidden md:inline">
              {members.length} {memberCountLabel} · {project.name}
            </span>
          </p>

          <SearchInput
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Szukaj członka..."
            aria-label="Szukaj członka"
            className="mt-5 w-full md:max-w-112.5"
          />

          <div className="text-fg-muted mt-7 hidden grid-cols-[minmax(0,45%)_180px_minmax(0,1fr)] px-1 text-[11px] font-semibold md:grid">
            <span>OSOBA</span>
            <span>ROLA W PROJEKCIE</span>
          </div>

          {filteredMembers.length > 0 ? (
            <ul className="mt-3 flex flex-col gap-1 md:gap-0">
              {filteredMembers.map((member) => (
                <ProjectMemberRow
                  key={member.id}
                  member={member}
                  onRoleChange={(role) => changeRole(member.id, role)}
                  onRemove={() => removeMember(member.id)}
                />
              ))}
            </ul>
          ) : (
            <p className="text-fg-muted py-8 text-center text-sm">
              Nie znaleziono członków.
            </p>
          )}
        </section>
      </main>

      <InviteProjectMemberModal
        isOpen={isInviteOpen}
        projectCode={project.code}
        onClose={() => setIsInviteOpen(false)}
        onInvite={inviteMember}
      />
    </>
  );
}
