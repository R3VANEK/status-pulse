type MemberAvatarProps = {
  initials: string;
};

export function MemberAvatar({ initials }: MemberAvatarProps) {
  return (
    <span className="bg-primary-soft text-on-primary-soft flex size-10 shrink-0 items-center justify-center rounded-full text-xs font-bold">
      {initials}
    </span>
  );
}
