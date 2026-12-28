import { useState } from "react";
import { Button, Field, Input, Screen } from "@/components/ui";
import { api, setAdminToken } from "@/lib/api";

export function AdminPage() {
  const [email, setEmail] = useState("admin@nexa.local");
  const [password, setPassword] = useState("");
  const [stats, setStats] = useState<Record<string, number> | null>(null);
  const [reports, setReports] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);

  async function login() {
    const res = await api.post<{ token: string }>("/api/v1/admin/login", { email, password });
    setAdminToken(res.token);
    const s = await api.adminGet<Record<string, number>>("/api/v1/admin/stats");
    const r = await api.adminGet<{ reports: any[] }>("/api/v1/admin/reports");
    const u = await api.adminGet<{ users: any[] }>("/api/v1/admin/users");
    setStats(s);
    setReports(r.reports);
    setUsers(u.users);
  }

  return (
    <Screen>
      <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Administration</p>
      <h1 className="font-display text-3xl">Nexa ops</h1>
      {!stats && (
        <div className="mt-6 space-y-3">
          <Field label="Email"><Input value={email} onChange={(e) => setEmail(e.target.value)} /></Field>
          <Field label="Password"><Input type="password" value={password} onChange={(e) => setPassword(e.target.value)} /></Field>
          <Button className="w-full" onClick={login}>Sign in</Button>
        </div>
      )}
      {stats && (
        <div className="mt-6 grid grid-cols-2 gap-3">
          {Object.entries(stats).map(([k, v]) => (
            <div key={k} className="rounded-2xl bg-ink-900 p-4">
              <div className="text-xs uppercase text-white/40">{k.replaceAll("_", " ")}</div>
              <div className="font-display text-3xl">{v}</div>
            </div>
          ))}
        </div>
      )}
      {users.length > 0 && (
        <div className="mt-6 space-y-2">
          <h2 className="font-medium">Users</h2>
          {users.map((u) => (
            <div key={u.id} className="flex justify-between rounded-2xl bg-ink-900 p-3 text-sm">
              <span>{u.public_name} · {u.account_status}</span>
              <button className="text-red-300" onClick={() => api.adminPost(`/api/v1/admin/users/${u.id}/status`, { status: "SUSPENDED" })}>Suspend</button>
            </div>
          ))}
        </div>
      )}
      {reports.length > 0 && (
        <div className="mt-6 space-y-2">
          <h2 className="font-medium">Reports</h2>
          {reports.map((r) => (
            <div key={r.id} className="rounded-2xl bg-ink-900 p-3 text-sm">
              {r.reason} · {r.target_type} · {r.status}
            </div>
          ))}
        </div>
      )}
    </Screen>
  );
}
