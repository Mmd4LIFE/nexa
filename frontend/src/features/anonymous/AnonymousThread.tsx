import { EyeOff, MoreVertical } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { toast } from "sonner";
import { api, getToken } from "@/lib/api";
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

type AnonMsg = { id: string; from_visitor: boolean; body: string; created_at: string; pending?: boolean };
type Session = {
  id: string;
  status: string;
  messages: AnonMsg[];
  reveal: { id: string | null; status: string };
};

export function AnonymousThread() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [session, setSession] = useState<Session | null>(null);
  const [messages, setMessages] = useState<AnonMsg[]>([]);
  const [body, setBody] = useState("");
  const [loading, setLoading] = useState(true);
  const [menu, setMenu] = useState(false);
  const listRef = useRef<HTMLDivElement>(null);
  const sendingRef = useRef(false);
  const stickToBottom = useRef(true);

  const load = useCallback(async () => {
    if (!id) return;
    const data = await api.get<Session>(`/api/v1/anonymous/sessions/${id}`);
    setSession(data);
    setMessages(data.messages);
    setLoading(false);
    if (stickToBottom.current) {
      requestAnimationFrame(() => scrollChatToBottom(listRef.current));
    }
  }, [id]);

  useEffect(() => {
    setLoading(true);
    setMessages([]);
    load().catch(() => setLoading(false));

    const token = getToken();
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${location.host}/ws?token=${encodeURIComponent(token || "")}`);
    ws.onmessage = (ev) => {
      const data = JSON.parse(ev.data);
      if (data.type === "anonymous_message" && data.session_id === id && !sendingRef.current) {
        load().catch(() => undefined);
      }
    };
    return () => ws.close();
  }, [id, load]);

  async function send() {
    const text = body.trim();
    if (!text || !id || sendingRef.current || session?.status !== "ACTIVE") return;
    sendingRef.current = true;
    const clientId = crypto.randomUUID();
    const optimistic: AnonMsg = {
      id: clientId,
      from_visitor: false,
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
      await api.post(`/api/v1/anonymous/sessions/${id}/messages`, { body: text });
      await load();
    } catch {
      setMessages((m) => m.filter((x) => x.id !== clientId));
      setBody(text);
      toast.error("Could not send");
    } finally {
      sendingRef.current = false;
    }
  }

  const revealStatus = session?.reveal.status;
  const subtitle =
    session?.status === "BLOCKED"
      ? "Blocked"
      : revealStatus === "ACCEPTED"
        ? "Identities revealed"
        : revealStatus === "REQUESTED"
          ? "Reveal requested"
          : "Identity hidden";

  const bubbles: BubbleMsg[] = messages.map((m) => ({
    id: m.id,
    mine: !m.from_visitor,
    body: m.body,
    created_at: m.created_at,
    pending: m.pending,
  }));

  return (
    <ChatScreen>
      <ChatHeader
        backTo="/app/chats"
        title="Anonymous"
        subtitle={subtitle}
        avatarFallback={<EyeOff size={16} />}
        extra={
          <button
            type="button"
            className="flex h-10 w-10 items-center justify-center text-white/60"
            aria-label="More"
            onClick={() => setMenu((v) => !v)}
          >
            <MoreVertical size={18} />
          </button>
        }
      />
      {menu && (
        <>
        <button type="button" className="absolute inset-0 z-10" aria-label="Close menu" onClick={() => setMenu(false)} />
        <div className="absolute right-3 top-16 z-20 w-48 overflow-hidden rounded-2xl border border-white/10 bg-[#17212b] text-sm shadow-xl">
          <button
            className="block w-full px-4 py-3 text-left hover:bg-white/5"
            onClick={async () => {
              setMenu(false);
              await api.post(`/api/v1/anonymous/sessions/${id}/reveal`, { as_visitor: false, session_id: id });
              toast.success("Reveal requested");
              load().catch(() => undefined);
            }}
          >
            Request reveal
          </button>
          {session?.reveal.id && session.reveal.status === "REQUESTED" && (
            <button
              className="block w-full px-4 py-3 text-left hover:bg-white/5"
              onClick={async () => {
                setMenu(false);
                await api.post(`/api/v1/anonymous/reveal/${session.reveal.id}/respond`, { accept: true });
                toast.success("Identities revealed");
                load().catch(() => undefined);
              }}
            >
              Accept reveal
            </button>
          )}
          <button
            className="block w-full px-4 py-3 text-left text-red-300 hover:bg-white/5"
            onClick={async () => {
              setMenu(false);
              await api.post(`/api/v1/anonymous/sessions/${id}/block`);
              toast.success("Blocked");
              navigate("/app/chats");
            }}
          >
            Block
          </button>
        </div>
        </>
      )}
      <ChatBody
        listRef={listRef}
        onScroll={() => {
          const el = listRef.current;
          if (!el) return;
          stickToBottom.current = el.scrollHeight - el.scrollTop - el.clientHeight < 80;
        }}
      >
        {loading && <p className="text-center text-sm text-white/40">Opening chat…</p>}
        {!loading && (
          <SystemNote>
            Messages stay anonymous until both of you agree to reveal. They cannot see who you are.
          </SystemNote>
        )}
        <MessageBubbles messages={bubbles} />
      </ChatBody>
      <ChatComposer
        value={body}
        onChange={setBody}
        onSend={() => void send()}
        maxLength={2000}
        disabled={session?.status === "BLOCKED"}
        placeholder={session?.status === "BLOCKED" ? "Conversation blocked" : "Message"}
      />
    </ChatScreen>
  );
}
