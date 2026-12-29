import { Navigate, useParams } from "react-router-dom";
import { useStore } from "@/store";
import { UserProfile } from "./UserProfile";

export function UserPage() {
  const { id } = useParams();
  const me = useStore((s) => s.me);
  if (!id) return <Navigate to="/app/profile" replace />;
  if (me?.id === id) return <Navigate to="/app/profile" replace />;
  return <UserProfile userId={id} />;
}
