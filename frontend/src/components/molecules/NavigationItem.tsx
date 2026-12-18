import { Link } from "@tanstack/react-router";
import { WorkspaceNavigationIcon } from "../atoms/WorkspaceNavigationIcon";
import type { NavigationItemDefinition } from "../navigationItems";

type NavigationItemProps = {
  item: NavigationItemDefinition;
  className: string;
  activeClassName: string;
  inactiveClassName: string;
};

export function NavigationItem({
  item,
  className,
  activeClassName,
  inactiveClassName,
}: NavigationItemProps) {
  const content = (
    <>
      <WorkspaceNavigationIcon name={item.icon} />
      {item.label}
    </>
  );

  if (item.to === null) {
    return (
      <button type="button" className={`${className} ${inactiveClassName}`}>
        {content}
      </button>
    );
  }

  return (
    <Link
      to={item.to}
      activeOptions={{ exact: true }}
      activeProps={{ className: activeClassName }}
      inactiveProps={{ className: inactiveClassName }}
      className={className}
    >
      {content}
    </Link>
  );
}
