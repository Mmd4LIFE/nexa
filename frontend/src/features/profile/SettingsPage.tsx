import { ArrowLeft } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Button } from "@/components/ui";
import { api, clearToken } from "@/lib/api";
import { useStore } from "@/store";
import type { Me, Profile } from "@/types";

export function SettingsPage() {
  const navigate = useNavigate();
  const { me, setMe } = useStore();
  const [profile, setProfile] = useState<Profile | null>(null);
  const [link, setLink] = useState("");

  useEffect(() => {
    api.get<Profile>("/api/v1/profiles/me").then(setProfile).catch(() => undefined);
    api.get<{ url: string }>("/api/v1/anonymous/link").then((d) => setLink(d.url)).catch(() => undefined);
  }, []);

  async function patchSettings(body: Record<string, unknown>) {
    const next = await api.patch<Me>("/api/v1/profiles/me/settings", body);
    setMe(next);
    const fresh = await api.get<Profile>("/api/v1/profiles/me");
    setProfile(fresh);
  }

  if (!me) return null;
  const settings = profile?.settings || {};

  return (
    <div className="mx-auto min-h-dvh w-full max-w-lg px-4 pb-16 pt-4">
      <button onClick={() => navigate("/app/profile")} className="mb-5 flex items-center gap-2 text-sm text-white/60">
        <ArrowLeft size={18} /> Profile
      </button>
      <h1 className="font-display text-3xl">Settings</h1>

      <section className="mt-6 rounded-3xl bg-ink-900 p-4">
        <p className="text-xs uppercase tracking-[0.2em] text-white/40">Anonymous link</p>
        <p className="mt-2 break-all text-sm text-bronze-400">{link || "Loading…"}</p>
        <p className="mt-2 text-xs text-white/40">This link stays the same. Anyone with it can message you anonymously.</p>
        <Button
          variant="ghost"
          className="mt-3 w-full"
          onClick={() => {
            navigator.clipboard.writeText(link);
            toast.success("Copied");
          }}
        >
          Copy anonymous link
        </Button>
      </section>

      <section className="mt-4 space-y-4 rounded-3xl bg-ink-900 p-4">
        <p className="text-xs uppercase tracking-[0.2em] text-white/40">Privacy</p>
        <Toggle
          label="Share Telegram profile"
          checked={Boolean(settings.telegram_profile_shared)}
          onChange={(v) => patchSettings({ telegram_profile_shared: v })}
        />
        <Toggle
          label="Anonymous inbox"
          checked={settings.anonymous_enabled !== false}
          onChange={(v) => patchSettings({ anonymous_enabled: v })}
        />
        <label className="block text-sm">
          Discovery
          <select
            className="mt-2 w-full rounded-2xl bg-ink-800 p-3"
            value={String(settings.discovery_availability || "ACTIVE")}
            onChange={(e) => patchSettings({ discovery_availability: e.target.value })}
          >
            <option value="ACTIVE">Active</option>
            <option value="PAUSED">Paused</option>
            <option value="HIDDEN">Hidden</option>
          </select>
        </label>
      </section>

      <section className="mt-4 space-y-4 rounded-3xl bg-ink-900 p-4">
        <p className="text-xs uppercase tracking-[0.2em] text-white/40">Notifications</p>
        <Toggle
          label="Messages"
          checked={settings.notify_messages !== false}
          onChange={(v) => patchSettings({ notify_messages: v })}
        />
        <Toggle
          label="Anonymous messages"
          checked={settings.notify_anonymous !== false}
          onChange={(v) => patchSettings({ notify_anonymous: v })}
        />
        <Toggle
          label="Connection requests"
          checked={settings.notify_connection_requests !== false}
          onChange={(v) => patchSettings({ notify_connection_requests: v })}
        />
      </section>

      <div className="mt-6 flex gap-2">
        <Button
          variant="ghost"
          className="flex-1"
          onClick={async () => {
            await api.post("/api/v1/auth/logout");
            clearToken();
            setMe(null);
          }}
        >
          Log out
        </Button>
        <Button
          variant="danger"
          className="flex-1"
          onClick={async () => {
            if (!confirm("Delete account?")) return;
            await api.delete("/api/v1/anonymous/account");
            clearToken();
            setMe(null);
          }}
        >
          Delete
        </Button>
      </div>
    </div>
  );
}

function Toggle({ label, checked, onChange }: { label: string; checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <label className="flex items-center justify-between text-sm">
      {label}
      <input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} />
    </label>
  );
}
