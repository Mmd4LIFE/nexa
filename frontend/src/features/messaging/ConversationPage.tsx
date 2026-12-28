import { useCallback, useEffect, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { api, getToken } from "@/lib/api";
import { haptic } from "@/lib/telegram";
import { useStore } from "@/store";
import {
  ChatBody,
  ChatComposer,
  ChatHeader,
  ChatScreen,
  MessageBubbles,
  scrollChatToBottom,
} from "./chatChrome";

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
  const stickToBottom = useRef(true);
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
      scrollChatToBottom(listRef.current);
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
          requestAnimationFrame(() => scrollChatToBottom(listRef.current));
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
    merge([optimistic], "append");
    haptic("light");
    stickToBottom.current = true;
    requestAnimationFrame(() => scrollChatToBottom(listRef.current));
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

  return (
    <ChatScreen>
      <ChatHeader
        backTo="/app/chats"
        avatar={other?.photo_url}
        title={other?.public_name || "Chat"}
        subtitle={typingOn ? "typing..." : other?.headline || "online"}
      />
      <ChatBody listRef={listRef} onScroll={onScroll}>
        {loadingOlder && <p className="mb-3 text-center text-[11px] text-white/35">Loading earlier messages…</p>}
        {!hasMore && !loading && messages.length > 0 && (
          <p className="mb-4 text-center text-[11px] text-white/30">Beginning of conversation</p>
        )}
        {loading && <p className="text-center text-sm text-white/40">Opening chat…</p>}
        {!loading && messages.length === 0 && (
          <p className="mt-16 text-center text-sm text-white/40">No messages yet. Say hi.</p>
        )}
        <MessageBubbles
          messages={messages.map((m) => ({
            id: m.id,
            mine: m.sender_id === me?.id,
            body: m.body,
            created_at: m.created_at,
            pending: m.pending,
          }))}
        />
        {typingOn && (
          <div className="mt-1 flex">
            <div className="rounded-2xl rounded-bl-md bg-[#182533] px-3 py-2 text-xs text-white/50">typing…</div>
          </div>
        )}
      </ChatBody>
      <ChatComposer
        value={body}
        onChange={setBody}
        onSend={() => void send()}
        onFocus={() => id && api.post(`/api/v1/conversations/${id}/typing`).catch(() => undefined)}
      />
    </ChatScreen>
  );
}
