import { useEffect, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { Button, Input, Screen } from "@/components/ui";
import { api, getToken } from "@/lib/api";
import { useStore } from "@/store";

type Msg = { id: string; sender_id: string; body: string; created_at: string };

export function ConversationPage() {
  const { id } = useParams();
  const me = useStore((s) => s.me);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [body, setBody] = useState("");
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!id) return;
    api.get<{ messages: Msg[] }>(`/api/v1/conversations/${id}/messages`).then((d) => setMessages(d.messages));
    api.post(`/api/v1/conversations/${id}/read`);
    const token = getToken();
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${location.host}/ws?token=${token}`);
    ws.onmessage = (ev) => {
      const data = JSON.parse(ev.data);
      if (data.type === "message" && data.conversation_id === id) {
        setMessages((m) => [...m, data.message]);
      }
    };
    return () => ws.close();
  }, [id]);

  useEffect(() => {
    end.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send() {
    if (!body.trim() || !id) return;
    const msg = await api.post<Msg>(`/api/v1/conversations/${id}/messages`, { body, client_id: crypto.randomUUID() });
    setMessages((m) => [...m, msg]);
    setBody("");
  }

  return (
    <Screen className="flex h-dvh flex-col pb-32">
      <h1 className="font-display text-2xl">Chat</h1>
      <div className="mt-4 flex-1 space-y-2 overflow-y-auto">
        {messages.map((m) => (
          <div key={m.id} className={`max-w-[80%] rounded-3xl px-4 py-2 text-sm ${m.sender_id === me?.id ? "ml-auto bg-bronze-500 text-ink-950" : "bg-ink-800"}`}>
            {m.body}
          </div>
        ))}
        <div ref={end} />
      </div>
      <div className="mt-3 flex gap-2">
        <Input value={body} onChange={(e) => setBody(e.target.value)} onFocus={() => id && api.post(`/api/v1/conversations/${id}/typing`)} placeholder="Message" />
        <Button onClick={send}>Send</Button>
      </div>
    </Screen>
  );
}
