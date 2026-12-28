import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { toast } from "sonner";
import { Button, Input, Screen } from "@/components/ui";
import { api } from "@/lib/api";

type Session = {
  id: string;
  messages: { id: string; from_visitor: boolean; body: string }[];
  reveal: { id: string | null; status: string };
};

export function AnonymousThread() {
  const { id } = useParams();
  const [session, setSession] = useState<Session | null>(null);
  const [body, setBody] = useState("");

  async function load() {
    if (!id) return;
    setSession(await api.get<Session>(`/api/v1/anonymous/sessions/${id}`));
  }

  useEffect(() => {
    load();
  }, [id]);

  async function send() {
    if (!id || !body.trim()) return;
    await api.post(`/api/v1/anonymous/sessions/${id}/messages`, { body });
    setBody("");
    load();
  }

  return (
    <Screen>
      <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Anonymous</p>
      <h1 className="font-display text-3xl">Unknown sender</h1>
      <p className="mt-1 text-sm text-white/40">Identity stays hidden until both of you agree to reveal.</p>
      <div className="mt-5 space-y-2">
        {session?.messages.map((m) => (
          <div key={m.id} className={`max-w-[80%] rounded-3xl px-4 py-2 text-sm ${m.from_visitor ? "bg-ink-800" : "ml-auto bg-bronze-500 text-ink-950"}`}>
            {m.body}
          </div>
        ))}
      </div>
      <div className="mt-4 flex gap-2">
        <Input value={body} onChange={(e) => setBody(e.target.value)} placeholder="Reply anonymously" />
        <Button onClick={send}>Send</Button>
      </div>
      <div className="mt-6 flex gap-2">
        <Button variant="ghost" onClick={async () => { await api.post(`/api/v1/anonymous/sessions/${id}/reveal`, { as_visitor: false, session_id: id }); toast.success("Reveal requested"); }}>
          Request reveal
        </Button>
        {session?.reveal.id && session.reveal.status === "REQUESTED" && (
          <Button onClick={async () => { await api.post(`/api/v1/anonymous/reveal/${session.reveal.id}/respond`, { accept: true }); toast.success("Identities revealed"); load(); }}>
            Accept reveal
          </Button>
        )}
        <Button variant="danger" onClick={async () => { await api.post(`/api/v1/anonymous/sessions/${id}/block`); toast.success("Blocked"); }}>
          Block
        </Button>
      </div>
    </Screen>
  );
}
