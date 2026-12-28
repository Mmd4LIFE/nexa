import { ArrowLeft, Send } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { Link, useParams } from "react-router-dom";
import { Avatar } from "@/components/ui";
import { api, getToken } from "@/lib/api";
import { haptic } from "@/lib/telegram";
import { dayKey, formatClock, formatDayLabel } from "@/lib/time";
import { useStore } from "@/store";

type Msg = {
  id: string;
  sender_id: string;
  body: string;
  created_at: string;
  client_id?: string | null;
  pending?: boolean;
};

type Other = {
  id: string;
  public_name: string | null;
  headline?: string | null;
  photo_url: string | null;
};

const PAGE = 30;

export function ConversationPage() {
  const { id } = useParams();
  const me = useStore((s) => s.me);
  const [other, setOther] = useState<Other | null>(null);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [hasMore, setHasMore] = useState(false);
  const [loading, setLoading] = useState(true);
  const [loadingOlder, setLoadingOlder] = useState(false);
  const [body, setBody] = useState("");
  const [typingOn, setTypingOn] = useState(false);
  const listRef = useRef<HTMLDivElement>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const stickToBottom = useRef(true);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const sendingRef = useRef(false);
  const meIdRef = useRef(me?.id);
  meIdRef.current = me?.id;

  const merge = useCallback((incoming: Msg[], mode: "replace" | "prepend" | "append") => {
    setMessages((current) => {
      const byId = new Map<string, Msg>();
      const clientToId = new Map<string, string>();
      const seed = mode === "replace" ? incoming : current;
      for (const m of seed) {
        byId.set(m.id, m);
        if (m.client_id) clientToId.set(m.client_id, m.id);
      }
      if (mode !== "replace") {
        for (const m of incoming) {
          if (m.client_id && clientToId.has(m.client_id)) {
            const oldId = clientToId.get(m.client_id)!;
            if (oldId !== m.id) byId.delete(oldId);
          }
          if (byId.has(m.id) && mode === "prepend") continue;
          byId.set(m.id, { ...byId.get(m.id), ...m, pending: false });
          if (m.client_id) clientToId.set(m.client_id, m.id);
        }
      }
      return Array.from(byId.values()).sort(
        (a, b) => a.created_at.localeCompare(b.created_at) || a.id.localeCompare(b.id),
      );
    });
  }, []);

  const loadLatest = useCallback(async () => {
    if (!id) return;
    const data = await api.get<{ messages: Msg[]; has_more: boolean }>(
      `/api/v1/conversations/${id}/messages?limit=${PAGE}`,
    );
    merge(data.messages, "replace");
    setHasMore(data.has_more);
    setLoading(false);
    requestAnimationFrame(() => {
      const el = listRef.current;
      if (el) el.scrollTop = el.scrollHeight;
      stickToBottom.current = true;
    });
  }, [id, merge]);

  const loadOlder = useCallback(async () => {
    if (!id || !hasMore || loadingOlder || messages.length === 0) return;
    const el = listRef.current;
    const prevHeight = el?.scrollHeight ?? 0;
    const prevTop = el?.scrollTop ?? 0;
    setLoadingOlder(true);
    try {
      const data = await api.get<{ messages: Msg[]; has_more: boolean }>(
        `/api/v1/conversations/${id}/messages?limit=${PAGE}&before=${messages[0].id}`,
      );
      merge(data.messages, "prepend");
      setHasMore(data.has_more);
      requestAnimationFrame(() => {
        if (!el) return;
        el.scrollTop = el.scrollHeight - prevHeight + prevTop;
      });
    } finally {
      setLoadingOlder(false);
    }
  }, [hasMore, id, loadingOlder, merge, messages]);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    setMessages([]);
    api.get<{ other: Other }>(`/api/v1/conversations/${id}`).then((d) => setOther(d.other)).catch(() => setOther(null));
    loadLatest().catch(() => setLoading(false));
    api.post(`/api/v1/conversations/${id}/read`).catch(() => undefined);

    const token = getToken();
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${location.host}/ws?token=${encodeURIComponent(token || "")}`);
    ws.onmessage = (ev) => {
      const data = JSON.parse(ev.data);
      if (data.type === "message" && data.conversation_id === id && data.message) {
        if (data.message.sender_id === meIdRef.current) return;
        merge([data.message], "append");
        api.post(`/api/v1/conversations/${id}/read`).catch(() => undefined);
        if (stickToBottom.current) {
          requestAnimationFrame(() => {
            const el = listRef.current;
            if (el) el.scrollTop = el.scrollHeight;
          });
        }
      }
      if (data.type === "typing" && data.conversation_id === id) {
        setTypingOn(true);
        window.setTimeout(() => setTypingOn(false), 4000);
      }
    };
    return () => ws.close();
  }, [id, loadLatest, merge]);

  function onScroll() {
    const el = listRef.current;
    if (!el) return;
    stickToBottom.current = el.scrollHeight - el.scrollTop - el.clientHeight < 80;
    if (el.scrollTop < 72) loadOlder();
  }

  async function send() {
    const text = body.trim();
    if (!text || !id || sendingRef.current) return;
    sendingRef.current = true;
    const clientId = crypto.randomUUID();
    const optimistic: Msg = {
      id: clientId,
      sender_id: me?.id || "",
      body: text,
      created_at: new Date().toISOString(),
      client_id: clientId,
      pending: true,
    };
    setBody("");
    if (textareaRef.current) textareaRef.current.style.height = "auto";
    merge([optimistic], "append");
    haptic("light");
    stickToBottom.current = true;
    requestAnimationFrame(() => {
      const el = listRef.current;
      if (el) el.scrollTop = el.scrollHeight;
    });
    try {
      const msg = await api.post<Msg>(`/api/v1/conversations/${id}/messages`, { body: text, client_id: clientId });
      merge([msg], "append");
    } catch {
      setMessages((m) => m.filter((x) => x.id !== clientId && x.client_id !== clientId));
      setBody(text);
    } finally {
      sendingRef.current = false;
    }
  }

  function onComposerChange(value: string) {
    setBody(value);
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`;
  }

  return (
    <div className="mx-auto flex h-dvh w-full max-w-lg flex-col bg-[#0e1621]">
      <header className="flex items-center gap-2 border-b border-white/5 bg-[#17212b] px-2 py-2 pt-[max(0.5rem,var(--tg-safe-top))]">
        <Link to="/app/chats" className="flex h-10 w-10 items-center justify-center text-bronze-400" aria-label="Back">
          <ArrowLeft size={22} />
        </Link>
        <Avatar src={other?.photo_url} name={other?.public_name} className="h-9 w-9" />
        <div className="min-w-0 flex-1">
          <div className="truncate text-[15px] font-medium">{other?.public_name || "Chat"}</div>
          <div className="truncate text-xs text-white/45">
            {typingOn ? "typing..." : other?.headline || "online"}
          </div>
        </div>
      </header>

      <div
        ref={listRef}
        onScroll={onScroll}
        className="no-scrollbar flex-1 overflow-y-auto px-3 py-3"
        style={{ background: "radial-gradient(120% 80% at 50% 0%, #1b2836 0%, #0e1621 70%)" }}
      >
        {loadingOlder && <p className="mb-3 text-center text-[11px] text-white/35">Loading earlier messages…</p>}
        {!hasMore && !loading && messages.length > 0 && (
          <p className="mb-4 text-center text-[11px] text-white/30">Beginning of conversation</p>
        )}
        {loading && <p className="text-center text-sm text-white/40">Opening chat…</p>}
        {!loading && messages.length === 0 && (
          <p className="mt-16 text-center text-sm text-white/40">No messages yet. Say hi.</p>
        )}
        {renderThread(messages, me?.id)}
        {typingOn && (
          <div className="mt-1 flex">
            <div className="rounded-2xl rounded-bl-md bg-[#182533] px-3 py-2 text-xs text-white/50">typing…</div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <form
        className="flex items-end gap-2 border-t border-white/5 bg-[#17212b] px-3 py-2 pb-[max(0.6rem,var(--tg-safe-bottom))]"
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
      >
        <textarea
          ref={textareaRef}
          rows={1}
          value={body}
          maxLength={4000}
          placeholder="Message"
          onChange={(e) => onComposerChange(e.target.value)}
          onFocus={() => id && api.post(`/api/v1/conversations/${id}/typing`).catch(() => undefined)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              e.stopPropagation();
              (e.currentTarget.form as HTMLFormElement | null)?.requestSubmit();
            }
          }}
          className="max-h-32 min-h-10 flex-1 resize-none rounded-2xl bg-[#0e1621] px-4 py-2.5 text-[15px] outline-none placeholder:text-white/30"
        />
        <button
          type="submit"
          disabled={!body.trim()}
          className="flex h-10 w-10 items-center justify-center rounded-full bg-bronze-500 text-ink-950 disabled:opacity-30"
          aria-label="Send"
        >
          <Send size={18} />
        </button>
      </form>
    </div>
  );
}

function renderThread(messages: Msg[], meId: string | undefined) {
  const nodes: ReactNode[] = [];
  let lastDay = "";
  messages.forEach((m, i) => {
    const day = dayKey(m.created_at);
    if (day !== lastDay) {
      lastDay = day;
      nodes.push(
        <div key={`d-${day}`} className="my-3 flex justify-center">
          <span className="rounded-full bg-black/30 px-3 py-1 text-[11px] text-white/70">{formatDayLabel(m.created_at)}</span>
        </div>,
      );
    }
    const mine = m.sender_id === meId;
    const prev = messages[i - 1];
    const next = messages[i + 1];
    const samePrev = prev && prev.sender_id === m.sender_id && dayKey(prev.created_at) === day;
    const sameNext = next && next.sender_id === m.sender_id && dayKey(next.created_at) === day;
    nodes.push(
      <div key={m.id} className={`flex ${mine ? "justify-end" : "justify-start"} ${samePrev ? "mt-0.5" : "mt-2"}`}>
        <div
          className={`max-w-[82%] px-3 py-1.5 text-[15px] leading-snug ${
            mine
              ? `bg-bronze-500 text-ink-950 ${sameNext ? "rounded-2xl rounded-br-md" : "rounded-2xl rounded-br-sm"}`
              : `bg-[#182533] text-sand-50 ${sameNext ? "rounded-2xl rounded-bl-md" : "rounded-2xl rounded-bl-sm"}`
          } ${m.pending ? "opacity-70" : ""}`}
        >
          <span className="whitespace-pre-wrap break-words">{m.body}</span>
          <span className={`ml-2 inline-block translate-y-0.5 text-[10px] ${mine ? "text-ink-950/55" : "text-white/35"}`}>
            {formatClock(new Date(m.created_at))}
          </span>
        </div>
      </div>,
    );
  });
  return nodes;
}
