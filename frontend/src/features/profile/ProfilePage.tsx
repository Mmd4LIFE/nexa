import { useStore } from "@/store";
import { UserProfile } from "./UserProfile";

export function ProfilePage() {
  const me = useStore((s) => s.me);
  if (!me) return null;
  return <UserProfile userId={me.id} own />;
}
