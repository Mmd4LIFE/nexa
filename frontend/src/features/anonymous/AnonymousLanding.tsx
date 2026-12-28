import { useCallback, useEffect, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { toast } from "sonner";
import { Screen } from "@/components/ui";
import { api } from "@/lib/api";
import { haptic } from "@/lib/telegram";
import {
  ChatBody,
  ChatComposer,
  ChatHeader,
  ChatScreen,
  MessageBubbles,
  SystemNote,
  scrollChatToBottom,
  type BubbleMsg,
} from "@/features/messaging/chatChrome";

const SESSION_KEY = (token: string) => `nexa_anon_${token}`;

type AnonMsg = { id: string; from_visitor: boolean; body: string; created_at: string; pending?: boolean };

export function AnonymousLanding() {
  const { token } = useParams();
  const [page, setPage] = useState<{ recipient_name: string; intro_message: string; photo_url: string | null } | null>(null);
  const [body, setBody] = useState("");
  const [unavailable, setUnavailable] = useState(false);
  const [messages, setMessages] = useState<AnonMsg[]>([]);
  const listRef = useRef<HTMLDivElement>(null);
  const sendingRef = useRef(false);
  const stickToBottom = useRef(true);

  const loadThread = useCallback(async (session: string) => {
    const data = await api.get<{ messages: AnonMsg[] }>(
      `/api/v1/anonymous/visitor?session_token=${encodeURIComponent(session)}`,
    );
    setMessages(data.messages);
    if (stickToBottom.current) {
      requestAnimationFrame(() => scrollChatToBottom(listRef.current));
    }
  }, []);

  useEffect(() => {
    if (!token) return;
    const encoded = encodeURIComponent(token);
    api
      .get<{ recipient_name: string; intro_message: string; photo_url: string | null }>(`/api/v1/anonymous/public/${encoded}`)
      .then(setPage)
      .catch(() => {
        setUnavailable(true);
        toast.error("This link is not available");
      });
    const session = localStorage.getItem(SESSION_KEY(token));
    if (session) loadThread(session).catch(() => undefined);
  }, [loadThread, token]);

  useEffect(() => {
    if (!token) return;
    const tick = () => {
      if (sendingRef.current) return;
      const session = localStorage.getItem(SESSION_KEY(token));
      if (session) loadThread(session).catch(() => undefined);
    };
    const t = window.setInterval(tick, 2500);
    return () => window.clearInterval(t);
  }, [loadThread, token]);

  async function send() {
    const text = body.trim();
    if (!token || !text || sendingRef.current) return;
    sendingRef.current = true;
    const clientId = crypto.randomUUID();
    const optimistic: AnonMsg = {
      id: clientId,
      from_visitor: true,
      body: text,
      created_at: new Date().toISOString(),
      pending: true,
    };
    setBody("");
    setMessages((m) => [...m, optimistic]);
    haptic("light");
    stickToBottom.current = true;
    requestAnimationFrame(() => scrollChatToBottom(listRef.current));
    try {
      const existing = localStorage.getItem(SESSION_KEY(token));
      const res = await api.post<{ session_token: string }>(`/api/v1/anonymous/public/${encodeURIComponent(token)}/messages`, {
        body: text,
        session_token: existing,
      });
      localStorage.setItem(SESSION_KEY(token), res.session_token);
      await loadThread(res.session_token);
    } catch (e) {
      setMessages((m) => m.filter((x) => x.id !== clientId));
      setBody(text);
      toast.error(e instanceof Error ? e.message : "Could not send");
    } finally {
      sendingRef.current = false;
    }
  }

  if (unavailable) {
    return (
      <Screen>
        <h1 className="font-display text-4xl">This link is not available</h1>
        <p className="mt-2 text-white/55">Ask them to share their anonymous link again from Profile.</p>
      </Screen>
    );
  }
  if (!page) {
    return (
      <ChatScreen>
        <p className="m-auto text-sm text-white/40">Opening chat…</p>
      </ChatScreen>
    );
  }

  const bubbles: BubbleMsg[] = messages.map((m) => ({
    id: m.id,
    mine: m.from_visitor,
    body: m.body,
    created_at: m.created_at,
    pending: m.pending,
  }));

  return (
    <ChatScreen>
      <ChatHeader
        avatar={page.photo_url}
        title={page.recipient_name || "Anonymous"}
        subtitle="They won’t see who you are"
      />
      <ChatBody
        listRef={listRef}
        onScroll={() => {
          const el = listRef.current;
          if (!el) return;
          stickToBottom.current = el.scrollHeight - el.scrollTop - el.clientHeight < 80;
        }}
      >
        <SystemNote>{page.intro_message || "Send an anonymous message. Your identity stays hidden."}</SystemNote>
        {messages.length === 0 && (
          <p className="mt-10 text-center text-sm text-white/40">Write something. They’ll see it as anonymous.</p>
        )}
        <MessageBubbles messages={bubbles} />
      </ChatBody>
      <ChatComposer value={body} onChange={setBody} onSend={() => void send()} maxLength={2000} placeholder="Anonymous message" />
    </ChatScreen>
  );
}
