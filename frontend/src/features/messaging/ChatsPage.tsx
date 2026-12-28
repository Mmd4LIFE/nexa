import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Avatar, Screen } from "@/components/ui";
import { api } from "@/lib/api";

type Conv = {
  id: string;
  unread_count: number;
  last_message: { body: string; created_at: string } | null;
  other: { id: string; public_name: string; photo_url: string | null };
};
type Anon = { id: string; last_message: string | null; unread_count: number; last_activity_at: string };

export function ChatsPage() {
  const [tab, setTab] = useState<"normal" | "anonymous">("normal");
  const [convs, setConvs] = useState<Conv[]>([]);
  const [anon, setAnon] = useState<Anon[]>([]);

  useEffect(() => {
    api.get<{ conversations: Conv[] }>("/api/v1/conversations/").then((d) => setConvs(d.conversations));
    api.get<{ sessions: Anon[] }>("/api/v1/anonymous/inbox").then((d) => setAnon(d.sessions));
  }, []);

  return (
    <Screen>
      <h1 className="font-display text-3xl">Chats</h1>
      <div className="mt-4 flex gap-2">
        <button onClick={() => setTab("normal")} className={`rounded-full px-3 py-1 text-sm ${tab === "normal" ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/60"}`}>Normal</button>
        <button onClick={() => setTab("anonymous")} className={`rounded-full px-3 py-1 text-sm ${tab === "anonymous" ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/60"}`}>Anonymous</button>
      </div>
      {tab === "normal" && (
        <div className="mt-5 space-y-2">
          {convs.map((c) => (
            <Link key={c.id} to={`/app/chats/${c.id}`} className="flex items-center gap-3 rounded-2xl bg-ink-900 p-3">
              <Avatar src={c.other.photo_url} name={c.other.public_name} className="h-12 w-12" />
              <div className="flex-1">
                <div className="flex justify-between">
                  <span className="font-medium">{c.other.public_name}</span>
                  {c.unread_count > 0 && <span className="rounded-full bg-bronze-500 px-2 text-xs text-ink-950">{c.unread_count}</span>}
                </div>
                <p className="truncate text-sm text-white/45">{c.last_message?.body || "No messages yet"}</p>
              </div>
            </Link>
          ))}
          {convs.length === 0 && <p className="text-sm text-white/40">Normal chat opens after a mutual connection.</p>}
        </div>
      )}
      {tab === "anonymous" && (
        <div className="mt-5 space-y-2">
          {anon.map((s) => (
            <Link key={s.id} to={`/app/anonymous/${s.id}`} className="block rounded-2xl bg-ink-900 p-4">
              <div className="flex justify-between text-sm">
                <span className="text-bronze-400">Anonymous visitor</span>
                {s.unread_count > 0 && <span className="text-bronze-400">{s.unread_count}</span>}
              </div>
              <p className="mt-1 truncate text-white/50">{s.last_message}</p>
            </Link>
          ))}
          {anon.length === 0 && <p className="text-sm text-white/40">Share your anonymous link from Profile.</p>}
        </div>
      )}
    </Screen>
  );
}
