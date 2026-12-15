import { useNavigate } from "@tanstack/react-router";
import { logout } from "../../api/auth";
import { Button } from "./Button";

export function LogoutButton() {
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await logout();
    } catch (error) {
      console.error("Could not log out:", error);
    } finally {
      await navigate({ to: "/login" });
    }
  };

  return (
    <Button variant="secondary" onClick={handleLogout}>
      Wyloguj się
    </Button>
  );
}
