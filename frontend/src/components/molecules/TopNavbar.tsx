import { Brand } from "../atoms/Brand";
import { SearchInput } from "../atoms/SearchInput";
import { UserAvatar } from "../atoms/UserAvatar";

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
