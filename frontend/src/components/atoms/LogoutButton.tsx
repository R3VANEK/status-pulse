import { useNavigate } from "@tanstack/react-router";
import { logout } from "../../api/auth";

type LogoutButtonProps = {
  onLogout: () => void;
};

export function LogoutButton({ onLogout }: LogoutButtonProps) {
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await logout();
    } catch (error) {
      console.error("Could not log out:", error);
    } finally {
      onLogout();
      await navigate({ to: "/login" });
    }
  };

  return (
    <button
      type="button"
      role="menuitem"
      onClick={handleLogout}
      className="text-fg hover:bg-primary-soft block w-full px-3 py-2 text-left text-sm"
    >
      Logout
    </button>
  );
}
