import { EyeOff } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Avatar, Screen } from "@/components/ui";
import { profilePath } from "@/features/profile/profilePath";
import { api } from "@/lib/api";
import { formatChatListTime } from "@/lib/time";
import { useStore } from "@/store";

type Conv = {
  id: string;
  unread_count: number;
  last_message: { body: string; created_at: string; sender_id: string } | null;
  other: { id: string; public_name: string; photo_url: string | null };
};
type Anon = {
  id: string;
  last_message: string | null;
  unread_count: number;
  last_activity_at: string;
  from_visitor?: boolean | null;
};

export function ChatsPage() {
  const me = useStore((s) => s.me);
  const setUnread = useStore((s) => s.setUnread);
  const [tab, setTab] = useState<"normal" | "anonymous">("normal");
  const [convs, setConvs] = useState<Conv[]>([]);
  const [anon, setAnon] = useState<Anon[]>([]);

  useEffect(() => {
    Promise.all([
      api.get<{ conversations: Conv[] }>("/api/v1/conversations/"),
      api.get<{ sessions: Anon[] }>("/api/v1/anonymous/inbox"),
    ]).then(([c, a]) => {
      setConvs(c.conversations);
      setAnon(a.sessions);
      setUnread(
        c.conversations.reduce((sum, x) => sum + (x.unread_count || 0), 0) +
          a.sessions.reduce((sum, x) => sum + (x.unread_count || 0), 0),
      );
    });
  }, [setUnread]);

  return (
    <Screen className="px-0">
      <div className="px-4">
        <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Chats</p>
        <h1 className="font-display text-3xl">Private conversations</h1>
        <div className="mt-4 flex gap-2">
          <button onClick={() => setTab("normal")} className={`rounded-full px-3 py-1 text-sm ${tab === "normal" ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/60"}`}>
            Normal
          </button>
          <button onClick={() => setTab("anonymous")} className={`rounded-full px-3 py-1 text-sm ${tab === "anonymous" ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/60"}`}>
            Anonymous
          </button>
        </div>
      </div>
      {tab === "normal" && (
        <div className="mt-3">
          {convs.map((c) => {
            const mine = c.last_message?.sender_id === me?.id;
            return (
              <div key={c.id} className="flex items-center gap-3 border-b border-white/5 px-4 py-3 hover:bg-white/[0.03]">
                <Link to={profilePath(c.other.id, me?.id)} className="shrink-0">
                  <Avatar src={c.other.photo_url} name={c.other.public_name} className="h-12 w-12" />
                </Link>
                <Link to={`/app/chats/${c.id}`} className="min-w-0 flex-1">
                  <div className="flex items-baseline justify-between gap-2">
                    <span className="truncate font-medium">{c.other.public_name}</span>
                    <span className="shrink-0 text-[11px] text-white/35">{formatChatListTime(c.last_message?.created_at)}</span>
                  </div>
                  <div className="mt-0.5 flex items-center gap-2">
                    <p className={`min-w-0 flex-1 truncate text-sm ${c.unread_count ? "text-white/80" : "text-white/45"}`}>
                      {c.last_message ? `${mine ? "You: " : ""}${c.last_message.body}` : "No messages yet"}
                    </p>
                    {c.unread_count > 0 && (
                      <span className="min-w-5 rounded-full bg-bronze-500 px-1.5 text-center text-[11px] font-medium text-ink-950">
                        {c.unread_count}
                      </span>
                    )}
                  </div>
                </Link>
              </div>
            );
          })}
          {convs.length === 0 && <p className="px-4 pt-6 text-sm text-white/40">Normal chat opens after a mutual connection.</p>}
        </div>
      )}
      {tab === "anonymous" && (
        <div className="mt-3">
          {anon.map((s) => (
            <Link key={s.id} to={`/app/anonymous/${s.id}`} className="flex items-center gap-3 border-b border-white/5 px-4 py-3 hover:bg-white/[0.03]">
              <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-ink-800 text-bronze-400">
                <EyeOff size={18} />
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex items-baseline justify-between gap-2">
                  <span className="truncate font-medium">Anonymous</span>
                  <span className="shrink-0 text-[11px] text-white/35">{formatChatListTime(s.last_activity_at)}</span>
                </div>
                <div className="mt-0.5 flex items-center gap-2">
                  <p className={`min-w-0 flex-1 truncate text-sm ${s.unread_count ? "text-white/80" : "text-white/45"}`}>
                    {s.last_message ? `${s.from_visitor === false ? "You: " : ""}${s.last_message}` : "No messages yet"}
                  </p>
                  {s.unread_count > 0 && (
                    <span className="min-w-5 rounded-full bg-bronze-500 px-1.5 text-center text-[11px] font-medium text-ink-950">
                      {s.unread_count}
                    </span>
                  )}
                </div>
              </div>
            </Link>
          ))}
          {anon.length === 0 && <p className="px-4 pt-6 text-sm text-white/40">Share your anonymous link from Profile.</p>}
        </div>
      )}
    </Screen>
  );
}
