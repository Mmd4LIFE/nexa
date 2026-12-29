import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Avatar, Button, Input, Screen } from "@/components/ui";
import { profilePath } from "@/features/profile/profilePath";
import { api } from "@/lib/api";
import { useStore } from "@/store";
import type { PersonCard } from "@/types";

export function NetworkPage() {
  const navigate = useNavigate();
  const me = useStore((s) => s.me);
  const [tab, setTab] = useState<"connections" | "in" | "out">("connections");
  const [q, setQ] = useState("");
  const [items, setItems] = useState<PersonCard[]>([]);

  async function load() {
    if (tab === "connections") {
      const data = await api.get<{ connections: PersonCard[] }>(`/api/v1/connections/?q=${encodeURIComponent(q)}`);
      setItems(data.connections);
    } else if (tab === "in") {
      const data = await api.get<{ requests: PersonCard[] }>("/api/v1/connections/requests/incoming");
      setItems(data.requests);
    } else {
      const data = await api.get<{ requests: PersonCard[] }>("/api/v1/connections/requests/outgoing");
      setItems(data.requests);
    }
  }

  useEffect(() => {
    load().catch(() => toast.error("Could not load network"));
  }, [tab]);

  return (
    <Screen>
      <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Network</p>
      <h1 className="font-display text-3xl">Your circle</h1>
      <div className="mt-4 flex gap-2">
        {(["connections", "in", "out"] as const).map((t) => (
          <button key={t} onClick={() => setTab(t)} className={`rounded-full px-3 py-1 text-sm ${tab === t ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/60"}`}>
            {t === "connections" ? "Connections" : t === "in" ? "Incoming" : "Outgoing"}
          </button>
        ))}
      </div>
      {tab === "connections" && (
        <Input className="mt-4" placeholder="Search" value={q} onChange={(e) => setQ(e.target.value)} onBlur={load} />
      )}
      <div className="mt-5 space-y-3">
        {items.map((item) => (
          <div key={item.id + (item.request_id || "")} className="flex items-center gap-3 rounded-2xl bg-ink-900 p-3">
            <Link to={profilePath(item.id, me?.id)} className="flex min-w-0 flex-1 items-center gap-3">
              <Avatar src={item.photo_url} name={item.public_name} className="h-12 w-12" />
              <div className="min-w-0 flex-1">
                <div className="font-medium">{item.public_name}{item.age ? `, ${item.age}` : ""}</div>
                <div className="truncate text-xs text-white/40">{item.headline}</div>
              </div>
            </Link>
            {tab === "in" && (
              <div className="flex gap-2">
                <Button className="px-3 py-2 text-xs" onClick={async () => { await api.post(`/api/v1/connections/requests/${item.request_id}/accept`); load(); }}>Accept</Button>
                <Button variant="ghost" className="px-3 py-2 text-xs" onClick={async () => { await api.post(`/api/v1/connections/requests/${item.request_id}/reject`); load(); }}>Reject</Button>
              </div>
            )}
            {tab === "out" && (
              <Button variant="ghost" className="px-3 py-2 text-xs" onClick={async () => { await api.post(`/api/v1/connections/requests/${item.request_id}/cancel`); load(); }}>Cancel</Button>
            )}
            {tab === "connections" && (
              <Button
                className="px-3 py-2 text-xs"
                onClick={async () => {
                  const conv = await api.post<{ id: string }>("/api/v1/conversations/open", { user_id: item.id });
                  navigate(`/app/chats/${conv.id}`);
                }}
              >
                Chat
              </Button>
            )}
          </div>
        ))}
        {items.length === 0 && <p className="text-sm text-white/40">Nothing here yet.</p>}
      </div>
    </Screen>
  );
}
