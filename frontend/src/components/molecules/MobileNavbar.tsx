import { NavigationItem } from "./NavigationItem";
import { NAVIGATION_ITEMS } from "../navigationItems";

export function MobileNavbar() {
  return (
    <nav
      aria-label="Nawigacja główna"
      className="border-line bg-surface fixed inset-x-0 bottom-0 z-20 grid grid-cols-3 border-t pb-[env(safe-area-inset-bottom)] md:hidden"
    >
      {NAVIGATION_ITEMS.map((item) => (
        <NavigationItem
          key={item.label}
          item={item}
          className="flex min-h-16 flex-col items-center justify-center gap-1 text-[11px] font-medium"
          activeClassName="text-primary"
          inactiveClassName="text-fg-muted"
        />
      ))}
    </nav>
  );
}
