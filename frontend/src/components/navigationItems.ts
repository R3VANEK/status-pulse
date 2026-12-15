export const NAVIGATION_ITEMS = [
  { to: "/projects", label: "Projekty", icon: "projects" },
  { to: null, label: "Zadania", icon: "tasks" },
  { to: null, label: "Czat", icon: "chat" },
] as const;

export type NavigationItemDefinition = (typeof NAVIGATION_ITEMS)[number];
export type NavigationIconName = NavigationItemDefinition["icon"];
