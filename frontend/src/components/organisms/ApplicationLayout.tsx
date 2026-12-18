import type { ReactNode } from "react";
import { MobileNavbar } from "../molecules/MobileNavbar";
import { TopNavbar } from "../molecules/TopNavbar";
import { LeftNavbar } from "./LeftNavbar";

type ApplicationLayoutProps = {
  children: ReactNode;
};

export function ApplicationLayout({ children }: ApplicationLayoutProps) {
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
