import { useId } from "react";
import type { FieldErrors } from "../../api/client";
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
  isSubmitting?: boolean;
  errorMessage?: string | null;
  fieldErrors?: FieldErrors;
};

export function NewProjectForm({
  onCancel,
  onSubmit,
  isSubmitting = false,
  errorMessage = null,
  fieldErrors,
}: NewProjectFormProps) {
  const id = useId();
  const showBannerError =
    Boolean(errorMessage) &&
    (!fieldErrors || Boolean(fieldErrors.non_field_errors?.length));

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
        <FormField
          label="Project name"
          htmlFor={`${id}-name`}
          required
          error={fieldErrors?.name?.[0]}
        >
          <TextInput
            id={`${id}-name`}
            name="name"
            required
            maxLength={60}
            disabled={isSubmitting}
            aria-invalid={Boolean(fieldErrors?.name)}
            placeholder="e.g. Project management app"
          />
        </FormField>

        <FormField
          label="Description"
          htmlFor={`${id}-description`}
          error={fieldErrors?.description?.[0]}
        >
          <TextArea
            id={`${id}-description`}
            name="description"
            maxLength={200}
            disabled={isSubmitting}
            aria-invalid={Boolean(fieldErrors?.description)}
            placeholder="Briefly describe the project's goal"
          />
        </FormField>

        <div className="grid gap-5 sm:grid-cols-2 sm:gap-6">
          <FormField
            label="Deadline"
            htmlFor={`${id}-deadline`}
            required
            error={fieldErrors?.deadline?.[0]}
          >
            <TextInput
              id={`${id}-deadline`}
              name="deadline"
              type="datetime-local"
              required
              disabled={isSubmitting}
              aria-invalid={Boolean(fieldErrors?.deadline)}
            />
          </FormField>
          <FormField
            label="Status"
            htmlFor={`${id}-status`}
            error={fieldErrors?.status?.[0]}
          >
            <Select
              id={`${id}-status`}
              name="status"
              defaultValue="planned"
              disabled={isSubmitting}
              aria-invalid={Boolean(fieldErrors?.status)}
            >
              {Object.entries(PROJECT_STATUS_LABELS).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </Select>
          </FormField>
        </div>

        {showBannerError && (
          <p
            role="alert"
            className="bg-danger-soft text-danger rounded-lg px-3.5 py-2.5 text-xs"
          >
            {errorMessage}
          </p>
        )}

        <p className="text-fg-muted text-xs">
          <span className="text-required">*</span> Required field
        </p>
      </div>

      <div className="border-line flex justify-end gap-3 border-t px-7 py-6">
        <Button variant="secondary" onClick={onCancel} disabled={isSubmitting}>
          Cancel
        </Button>
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Creating..." : "Create project"}
        </Button>
      </div>
    </form>
  );
}
