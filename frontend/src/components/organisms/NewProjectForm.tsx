import { useId } from "react";
import {
  PROJECT_STATUS_LABELS,
  type NewProjectInput,
  type ProjectStatus,
} from "../../types/project";
import { Button } from "../atoms/Button";
import { Select } from "../atoms/Select";
import { TextArea } from "../atoms/TextArea";
import { TextInput } from "../atoms/TextInput";
import { FormField } from "../molecules/FormField";

type NewProjectFormProps = {
  onCancel: () => void;
  onSubmit: (values: NewProjectInput) => void;
};

export function NewProjectForm({ onCancel, onSubmit }: NewProjectFormProps) {
  const id = useId();

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        const formData = new FormData(event.currentTarget);

        onSubmit({
          name: String(formData.get("name") ?? ""),
          description: String(formData.get("description") ?? ""),
          deadline: String(formData.get("deadline") ?? ""),
          status: formData.get("status") as ProjectStatus,
        });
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
          <FormField label="Deadline" htmlFor={`${id}-deadline`} required>
            <TextInput
              id={`${id}-deadline`}
              name="deadline"
              type="date"
              required
            />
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

        <p className="text-fg-muted text-xs">
          <span className="text-required">*</span> Required field
        </p>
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
