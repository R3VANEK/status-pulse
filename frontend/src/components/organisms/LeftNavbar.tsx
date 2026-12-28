import { useState } from "react";
import { Brand } from "../atoms/Brand";
import { LogoutButton } from "../atoms/LogoutButton";
import { UserAvatar } from "../atoms/UserAvatar";
import { NavigationItem } from "../molecules/NavigationItem";
import { NAVIGATION_ITEMS } from "../navigationItems";

export function LeftNavbar() {
  const [isAccountMenuOpen, setIsAccountMenuOpen] = useState(false);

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
          {NAVIGATION_ITEMS.map((item) => (
            <NavigationItem
              key={item.label}
              item={item}
              className="rounded-control flex h-11 items-center gap-3 px-2 text-sm transition-colors"
              activeClassName="bg-primary-soft text-on-primary-soft font-semibold"
              inactiveClassName="text-fg-muted hover:bg-surface-muted hover:text-fg"
            />
          ))}
        </div>
      </nav>

      <div className="border-line relative border-t px-1 py-6">
        <button
          type="button"
          aria-label="Account options for John Doe"
          aria-haspopup="menu"
          aria-expanded={isAccountMenuOpen}
          onClick={() => setIsAccountMenuOpen((isOpen) => !isOpen)}
          className="hover:bg-surface-muted rounded-control flex w-full items-center gap-3 px-1 py-2 text-left"
        >
          <UserAvatar className="size-10" />
          <div className="min-w-0">
            <p className="text-fg truncate text-sm font-semibold">John Doe</p>
            <p className="text-fg-muted mt-1 text-xs">Student</p>
          </div>
        </button>

        {isAccountMenuOpen && (
          <>
            <button
              type="button"
              aria-label="Close account menu"
              onClick={() => setIsAccountMenuOpen(false)}
              className="fixed inset-0 z-10 cursor-default"
            />
            <div
              role="menu"
              className="border-line bg-surface-raised absolute bottom-full left-0 z-20 mb-2 w-full min-w-36 rounded-lg border py-1 text-left shadow-lg"
            >
              <LogoutButton onLogout={() => setIsAccountMenuOpen(false)} />
            </div>
          </>
        )}
      </div>
    </aside>
  );
}
