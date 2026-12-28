import { useEffect, useState } from "react";
import { toast } from "sonner";
import { Button, Field, Input, Screen } from "@/components/ui";
import { api, clearToken } from "@/lib/api";
import { MAX_UPLOAD_BYTES, prepareImage } from "@/lib/image";
import { useStore } from "@/store";

export function ProfilePage() {
  const { me, setMe } = useStore();
  const [profile, setProfile] = useState<any>(null);
  const [link, setLink] = useState("");

  useEffect(() => {
    api.get("/api/v1/profiles/me").then(setProfile);
    api.get<{ url: string }>("/api/v1/anonymous/link").then((d) => setLink(d.url));
  }, []);

  if (!me) return null;

  return (
    <Screen>
      <div className="flex items-end justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Profile</p>
          <h1 className="font-display text-3xl">{me.public_name}</h1>
          <p className="text-white/50">{me.headline}</p>
        </div>
        {me.photo_url && <img src={me.photo_url} className="h-16 w-16 rounded-full object-cover" alt="" />}
      </div>
      {profile?.completion != null && (
        <div className="mt-4 rounded-2xl bg-ink-900 p-3 text-sm text-white/60">Profile {profile.completion}% complete</div>
      )}
      <div className="mt-6 space-y-3 rounded-3xl bg-ink-900 p-4">
        <p className="text-xs uppercase tracking-[0.2em] text-white/40">Anonymous link</p>
        <p className="break-all text-sm text-bronze-400">{link}</p>
        <div className="flex gap-2">
          <Button variant="ghost" className="flex-1" onClick={() => { navigator.clipboard.writeText(link); toast.success("Copied"); }}>Copy</Button>
          <Button variant="ghost" className="flex-1" onClick={async () => { const d = await api.post<{ url: string }>("/api/v1/anonymous/link/rotate"); setLink(d.url); toast.success("Link rotated"); }}>Rotate</Button>
        </div>
      </div>
      <div className="mt-4 space-y-3 rounded-3xl bg-ink-900 p-4">
        <Field label="Headline">
          <Input defaultValue={me.headline || ""} onBlur={(e) => api.patch("/api/v1/profiles/me", { headline: e.target.value })} />
        </Field>
        <Field label="City">
          <Input defaultValue={me.city || ""} onBlur={(e) => api.patch("/api/v1/profiles/me", { city: e.target.value })} />
        </Field>
        <label className="flex items-center justify-between text-sm">
          Share Telegram profile
          <input type="checkbox" defaultChecked={Boolean(me.settings.telegram_profile_shared)} onChange={(e) => api.patch("/api/v1/profiles/me/settings", { telegram_profile_shared: e.target.checked })} />
        </label>
        <label className="flex items-center justify-between text-sm">
          Anonymous inbox
          <input type="checkbox" defaultChecked={Boolean(me.settings.anonymous_enabled)} onChange={(e) => api.patch("/api/v1/profiles/me/settings", { anonymous_enabled: e.target.checked })} />
        </label>
        <label className="block text-sm">Discovery
          <select className="mt-2 w-full rounded-2xl bg-ink-800 p-3" defaultValue={String(me.settings.discovery_availability)} onChange={(e) => api.patch("/api/v1/profiles/me/settings", { discovery_availability: e.target.value })}>
            <option value="ACTIVE">Active</option>
            <option value="PAUSED">Paused</option>
            <option value="HIDDEN">Hidden</option>
          </select>
        </label>
        <input type="file" accept="image/jpeg,image/png,image/webp" onChange={async (e) => {
          const file = e.target.files?.[0];
          e.target.value = "";
          if (!file) return;
          try {
            if (file.size > MAX_UPLOAD_BYTES) throw new Error("Image must be under 5 MB");
            const blob = await prepareImage(file);
            const body = new FormData();
            body.append("file", blob, "photo.jpg");
            await api.post("/api/v1/profiles/media", body);
            const me = await api.get("/api/v1/auth/me");
            setMe(me as any);
            toast.success("Photo updated");
          } catch (err) {
            toast.error(err instanceof Error ? err.message : "Upload failed");
          }
        }} />
        <p className="text-xs text-white/40">JPEG, PNG, or WebP · max 5 MB · saved at 1080px</p>
      </div>
      <div className="mt-4 flex gap-2">
        <Button variant="ghost" className="flex-1" onClick={async () => { await api.post("/api/v1/auth/logout"); clearToken(); setMe(null); }}>Log out</Button>
        <Button variant="danger" className="flex-1" onClick={async () => { if (confirm("Delete account?")) { await api.delete("/api/v1/anonymous/account"); clearToken(); setMe(null); } }}>Delete</Button>
      </div>
    </Screen>
  );
}
