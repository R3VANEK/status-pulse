import { useId } from "react";
import { MOCK_CURRENT_USER } from "../../mocks/users";
import { PROJECT_STATUS_LABELS } from "../../types/project";
import { Button } from "../atoms/Button";
import { Select } from "../atoms/Select";
import { TextArea } from "../atoms/TextArea";
import { TextInput } from "../atoms/TextInput";
import { FormField } from "../molecules/FormField";

type NewProjectFormProps = {
  onCancel: () => void;
  onSubmit: () => void;
};

export function NewProjectForm({ onCancel, onSubmit }: NewProjectFormProps) {
  const id = useId();

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit();
      }}
    >
      <div className="flex flex-col gap-5 px-7 pt-7 pb-6">
        <FormField label="Project name" htmlFor={`${id}-name`} required>
          <TextInput
            id={`${id}-name`}
            name="name"
            required
            placeholder="e.g. Project management app"
          />
        </FormField>

        <FormField label="Description" htmlFor={`${id}-description`}>
          <TextArea
            id={`${id}-description`}
            name="description"
            placeholder="Briefly describe the project's goal"
          />
        </FormField>

        <div className="grid gap-5 sm:grid-cols-2 sm:gap-6">
          <FormField label="Deadline" htmlFor={`${id}-deadline`}>
            <TextInput id={`${id}-deadline`} name="deadline" type="date" />
          </FormField>
          <FormField label="Status" htmlFor={`${id}-status`}>
            <Select id={`${id}-status`} name="status" defaultValue="planned">
              {Object.entries(PROJECT_STATUS_LABELS).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </Select>
          </FormField>
        </div>

        <FormField label="Members" htmlFor={`${id}-members`}>
          <TextInput
            id={`${id}-members`}
            type="search"
            placeholder="Search people by name or email"
          />
          <div className="bg-surface-muted flex items-center gap-3 rounded-lg px-3.5 py-3">
            <span className="bg-primary-soft text-on-primary-soft flex size-7 items-center justify-center rounded-full text-xs font-semibold">
              {MOCK_CURRENT_USER.initials}
            </span>
            <span className="text-fg text-[13px] font-semibold">
              {MOCK_CURRENT_USER.name}
            </span>
            <span className="text-fg-muted ml-auto text-xs">Owner</span>
          </div>
        </FormField>

        <p className="text-fg-muted text-xs">* Required field</p>
      </div>

      <div className="border-line flex justify-end gap-3 border-t px-7 py-6">
        <Button variant="secondary" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit">Create project</Button>
      </div>
    </form>
  );
}
