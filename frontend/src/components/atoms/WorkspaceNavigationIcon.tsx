import type { ReactNode } from "react";
import type { NavigationIconName } from "../navigationItems";

const ICONS: Record<NavigationIconName, ReactNode> = {
  projects: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      aria-hidden="true"
      className="size-6"
    >
      <path
        d="M3 7a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"
        strokeLinejoin="round"
      />
    </svg>
  ),
  tasks: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      aria-hidden="true"
      className="size-6"
    >
      <rect x="3" y="3" width="18" height="18" rx="3" />
      <path d="m7 12 3 3 7-7" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  chat: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      aria-hidden="true"
      className="size-6"
    >
      <path
        d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v9a2.5 2.5 0 0 1-2.5 2.5H10l-6 4z"
        strokeLinejoin="round"
      />
    </svg>
  ),
};

type WorkspaceNavigationIconProps = {
  name: NavigationIconName;
};

export function WorkspaceNavigationIcon({
  name,
}: WorkspaceNavigationIconProps) {
  return ICONS[name];
}
