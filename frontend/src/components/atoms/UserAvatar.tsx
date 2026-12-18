type UserAvatarProps = {
  className?: string;
};

export function UserAvatar({ className = "" }: UserAvatarProps) {
  return (
    <span
      className={`bg-primary-soft text-on-primary-soft flex shrink-0 items-center justify-center rounded-full text-xs font-bold ${className}`}
    >
      JD
    </span>
  );
}
