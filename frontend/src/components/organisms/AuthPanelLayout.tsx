import type { ReactNode } from "react";
import { Brand } from "../atoms/Brand";

type AuthPanelLayoutProps = {
  children: ReactNode;
};

export function AuthPanelLayout({ children }: AuthPanelLayoutProps) {
  return (
    <main className="bg-page min-h-screen px-5 pt-[34px] md:pt-[70px]">
      <div className="mx-auto w-full max-w-[460px]">
        <Brand />
        {children}
      </div>
    </main>
  );
}
