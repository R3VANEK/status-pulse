import { useId, type FormEvent } from "react";
import { Button } from "../atoms/Button";
import { Select } from "../atoms/Select";
import { TextInput } from "../atoms/TextInput";
import { FormField } from "../molecules/FormField";
import { Modal } from "./Modal";
import type { ProjectRole } from "../../types/projectMember";

type InviteProjectMemberModalProps = {
  isOpen: boolean;
  projectCode: string;
  onClose: () => void;
  onInvite: (email: string, role: ProjectRole) => void;
};

export function InviteProjectMemberModal({
  isOpen,
  projectCode,
  onClose,
  onInvite,
}: InviteProjectMemberModalProps) {
  const id = useId();

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const email = String(formData.get("email") ?? "").trim();
    const role = String(formData.get("role") ?? "student") as ProjectRole;

    if (email) {
      onInvite(email, role);
      event.currentTarget.reset();
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Zaproś osobę"
      description={`Dodaj uczestnika do projektu ${projectCode}.`}
      className="md:max-w-[520px]"
    >
      <form onSubmit={handleSubmit}>
        <div className="flex flex-col gap-5 px-7 pt-7 pb-6">
          <FormField label="Adres e-mail" htmlFor={`${id}-email`} required>
            <TextInput
              id={`${id}-email`}
              name="email"
              type="email"
              required
              placeholder="Wpisz adres e-mail"
            />
          </FormField>

          <FormField label="Rola w projekcie" htmlFor={`${id}-role`}>
            <Select id={`${id}-role`} name="role" defaultValue="student">
              <option value="student">Student</option>
              <option value="supervisor">Prowadzący</option>
            </Select>
          </FormField>

          <p className="text-fg-muted text-xs">
            Dostępne role: Student, Prowadzący
          </p>
        </div>

        <div className="border-line flex justify-between border-t px-7 py-6">
          <Button variant="secondary" onClick={onClose}>
            Anuluj
          </Button>
          <Button type="submit">Wyślij zaproszenie</Button>
        </div>
      </form>
    </Modal>
  );
}
