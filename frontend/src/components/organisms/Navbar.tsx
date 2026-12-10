import type { ReactNode } from "react";
import { Link } from "@tanstack/react-router";
import { SearchInput } from "../atoms/SearchInput";

const NAV_ITEMS = [
  { to: "/projects", label: "Projekty", icon: "projects" },
  { to: null, label: "Zadania", icon: "tasks" },
  { to: null, label: "Czat", icon: "chat" },
] as const;

function NavIcon({ name }: { name: (typeof NAV_ITEMS)[number]["icon"] }) {
  if (name === "projects") {
    return (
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
    );
  }

  if (name === "tasks") {
    return (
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
    );
  }

  return (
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
  );
}

function Brand() {
  return (
    <div className="flex items-center gap-3">
      <span className="bg-primary text-on-primary flex size-9 items-center justify-center rounded-xl text-lg font-bold">
        S
      </span>
      <span className="text-fg text-lg font-bold">Status Pulse</span>
    </div>
  );
}

function UserAvatar({ className = "" }: { className?: string }) {
  return (
    <span
      className={`bg-primary-soft text-on-primary-soft flex size-10 shrink-0 items-center justify-center rounded-full text-xs font-bold ${className}`}
    >
      JD
    </span>
  );
}

function NavigationItem({
  item,
  mobile = false,
}: {
  item: (typeof NAV_ITEMS)[number];
  mobile?: boolean;
}) {
  const className = mobile
    ? "flex min-h-16 flex-col items-center justify-center gap-1 text-[11px] font-medium"
    : "flex h-11 items-center gap-3 rounded-control px-2 text-sm transition-colors";
  const inactiveClass = mobile
    ? "text-fg-muted"
    : "text-fg-muted hover:bg-surface-muted hover:text-fg";
  const content = (
    <>
      <NavIcon name={item.icon} />
      {item.label}
    </>
  );

  if (item.to === null) {
    return (
      <button type="button" className={`${className} ${inactiveClass}`}>
        {content}
      </button>
    );
  }

  return (
    <Link
      to={item.to}
      activeOptions={{ exact: true }}
      activeProps={{
        className: mobile
          ? "text-primary"
          : "bg-primary-soft text-on-primary-soft font-semibold",
      }}
      inactiveProps={{ className: inactiveClass }}
      className={className}
    >
      {content}
    </Link>
  );
}

export function LeftNavbar() {
  return (
    <aside className="border-line bg-surface hidden w-60 shrink-0 flex-col border-r px-4 md:flex">
      <div className="flex h-[76px] items-center px-2">
        <Brand />
      </div>

      <nav aria-label="Przestrzeń pracy" className="mt-10 flex-1">
        <p className="text-fg-muted px-2 text-[10px] font-bold tracking-wider uppercase">
          Przestrzeń pracy
        </p>
        <div className="mt-4 flex flex-col gap-2">
          {NAV_ITEMS.map((item) => (
            <NavigationItem key={item.label} item={item} />
          ))}
        </div>
      </nav>

      <div className="border-line flex items-center gap-3 border-t px-1 py-6">
        <UserAvatar />
        <div className="min-w-0">
          <p className="text-fg truncate text-sm font-semibold">John Doe</p>
          <p className="text-fg-muted mt-1 text-xs">Student</p>
        </div>
      </div>
    </aside>
  );
}

export function TopNavbar() {
  return (
    <header className="border-line bg-surface flex h-[76px] items-center justify-between border-b px-5 md:px-9">
      <div className="md:hidden">
        <Brand />
      </div>
      <SearchInput
        aria-label="Szukaj w aplikacji"
        placeholder="Szukaj w aplikacji"
        className="hidden w-full max-w-sm md:block"
      />
      <UserAvatar className="size-9 md:hidden" />
    </header>
  );
}

export function MobileNavbar() {
  return (
    <nav
      aria-label="Nawigacja główna"
      className="border-line bg-surface fixed inset-x-0 bottom-0 z-20 grid grid-cols-3 border-t pb-[env(safe-area-inset-bottom)] md:hidden"
    >
      {NAV_ITEMS.map((item) => (
        <NavigationItem key={item.label} item={item} mobile />
      ))}
    </nav>
  );
}

export function ApplicationLayout({ children }: { children: ReactNode }) {
  return (
    <div className="bg-page flex min-h-screen">
      <LeftNavbar />
      <div className="flex min-w-0 flex-1 flex-col">
        <TopNavbar />
        <div className="min-h-0 flex-1 pb-20 md:pb-0">{children}</div>
      </div>
      <MobileNavbar />
    </div>
  );
}
