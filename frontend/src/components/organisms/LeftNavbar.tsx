import { Brand } from "../atoms/Brand";
import { UserAvatar } from "../atoms/UserAvatar";
import { NavigationItem } from "../molecules/NavigationItem";
import { NAVIGATION_ITEMS } from "../navigationItems";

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

      <div className="border-line flex items-center gap-3 border-t px-1 py-6">
        <UserAvatar className="size-10" />
        <div className="min-w-0">
          <p className="text-fg truncate text-sm font-semibold">John Doe</p>
          <p className="text-fg-muted mt-1 text-xs">Student</p>
        </div>
      </div>
    </aside>
  );
}
