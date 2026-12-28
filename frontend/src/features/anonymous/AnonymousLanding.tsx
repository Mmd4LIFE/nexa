import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { toast } from "sonner";
import { Button, Input, Screen } from "@/components/ui";
import { api } from "@/lib/api";

const SESSION_KEY = (token: string) => `nexa_anon_${token}`;

export function AnonymousLanding() {
  const { token } = useParams();
  const [page, setPage] = useState<{ recipient_name: string; intro_message: string; photo_url: string | null } | null>(null);
  const [body, setBody] = useState("");
  const [messages, setMessages] = useState<{ id: string; from_visitor: boolean; body: string }[]>([]);

  useEffect(() => {
    if (!token) return;
    api.get<{ recipient_name: string; intro_message: string; photo_url: string | null }>(`/api/v1/anonymous/public/${token}`).then(setPage).catch(() => toast.error("This link is not available"));
    const session = localStorage.getItem(SESSION_KEY(token));
    if (session) {
      api.get<{ messages: { id: string; from_visitor: boolean; body: string }[] }>(`/api/v1/anonymous/visitor?session_token=${session}`).then((d) => setMessages(d.messages));
    }
  }, [token]);

  async function send() {
    if (!token || !body.trim()) return;
    const existing = localStorage.getItem(SESSION_KEY(token));
    const res = await api.post<{ session_token: string }>(`/api/v1/anonymous/public/${token}/messages`, {
      body,
      session_token: existing,
    });
    localStorage.setItem(SESSION_KEY(token), res.session_token);
    setBody("");
    const thread = await api.get<{ messages: typeof messages }>(`/api/v1/anonymous/visitor?session_token=${res.session_token}`);
    setMessages(thread.messages);
  }

  if (!page) return <Screen>Loading…</Screen>;

  return (
    <Screen>
      {page.photo_url && <img src={page.photo_url} className="mx-auto h-24 w-24 rounded-full object-cover" alt="" />}
      <h1 className="mt-4 font-display text-4xl">Message {page.recipient_name} anonymously</h1>
      <p className="mt-2 text-white/55">{page.intro_message}</p>
      <div className="mt-6 space-y-2">
        {messages.map((m) => (
          <div key={m.id} className={`rounded-3xl px-4 py-2 text-sm ${m.from_visitor ? "ml-auto max-w-[80%] bg-bronze-500 text-ink-950" : "max-w-[80%] bg-ink-800"}`}>
            {m.body}
          </div>
        ))}
      </div>
      <div className="mt-6 space-y-3">
        <Input value={body} onChange={(e) => setBody(e.target.value)} placeholder="Write an anonymous message" />
        <Button className="w-full" onClick={send}>
          Send anonymously
        </Button>
      </div>
    </Screen>
  );
}
