import { ArrowLeft, Camera } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Avatar, Button, Field, Input } from "@/components/ui";
import { api } from "@/lib/api";
import { MAX_UPLOAD_BYTES, prepareImage } from "@/lib/image";
import { useStore } from "@/store";
import type { Me, Profile } from "@/types";

type Interest = { id: string; slug: string; label: string };

export function EditProfilePage() {
  const navigate = useNavigate();
  const { me, setMe } = useStore();
  const [profile, setProfile] = useState<Profile | null>(null);
  const [interests, setInterests] = useState<Interest[]>([]);
  const [form, setForm] = useState({
    public_name: "",
    headline: "",
    bio: "",
    occupation: "",
    company: "",
    city: "",
    gender: "",
  });
  const [selected, setSelected] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);

  async function load() {
    const [data, catalog] = await Promise.all([
      api.get<Profile>("/api/v1/profiles/me"),
      api.get<{ interests: Interest[] }>("/api/v1/profiles/interests"),
    ]);
    setProfile(data);
    setInterests(catalog.interests);
    setSelected(data.interest_ids || []);
    setForm({
      public_name: data.public_name || "",
      headline: data.headline || "",
      bio: data.bio || "",
      occupation: data.occupation || "",
      company: data.company || "",
      city: data.city || "",
      gender: data.gender || "",
    });
  }

  useEffect(() => {
    load().catch(() => toast.error("Could not load profile"));
  }, []);

  async function save() {
    if (form.public_name.trim().length < 2) return toast.error("Enter a public name");
    setBusy(true);
    try {
      const next = await api.patch<Me>("/api/v1/profiles/me", {
        public_name: form.public_name.trim(),
        headline: form.headline.trim(),
        bio: form.bio.trim(),
        occupation: form.occupation.trim(),
        company: form.company.trim(),
        city: form.city.trim(),
        gender: form.gender || null,
      });
      await api.put("/api/v1/profiles/me/interests", { interest_ids: selected });
      setMe({ ...me!, ...next });
      toast.success("Profile saved");
      navigate("/app/profile");
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not save");
    } finally {
      setBusy(false);
    }
  }

  async function upload(file: File) {
    try {
      if (file.size > MAX_UPLOAD_BYTES) throw new Error("Image must be under 5 MB");
      const blob = await prepareImage(file);
      const body = new FormData();
      body.append("file", blob, "photo.jpg");
      await api.post("/api/v1/profiles/media", body);
      const next = await api.get<Me>("/api/v1/auth/me");
      setMe(next);
      await load();
      toast.success("Profile photo updated");
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Upload failed");
    }
  }

  if (!profile) {
    return <div className="mx-auto min-h-dvh max-w-lg px-4 pt-10 text-sm text-white/40">Loading…</div>;
  }

  return (
    <div className="mx-auto min-h-dvh w-full max-w-lg px-4 pb-16 pt-4">
      <div className="mb-5 flex items-center justify-between">
        <button onClick={() => navigate("/app/profile")} className="flex items-center gap-2 text-sm text-white/60">
          <ArrowLeft size={18} /> Profile
        </button>
        <button onClick={() => void save()} disabled={busy} className="text-sm font-medium text-bronze-400">
          {busy ? "Saving…" : "Save"}
        </button>
      </div>
      <h1 className="font-display text-3xl">Edit profile</h1>

      <div className="mt-6 flex flex-col items-center">
        <label className="relative cursor-pointer">
          <Avatar src={profile.photo_url} name={profile.public_name} className="h-24 w-24 text-3xl ring-2 ring-bronze-500/40" />
          <span className="absolute -bottom-1 -right-1 flex h-8 w-8 items-center justify-center rounded-full bg-bronze-500 text-ink-950">
            <Camera size={14} />
          </span>
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (file) void upload(file);
            }}
          />
        </label>
        <p className="mt-3 text-xs text-white/35">One profile picture · JPEG, PNG, or WebP · max 5 MB</p>
      </div>

      <div className="mt-6 space-y-4">
        <Field label="Name">
          <Input value={form.public_name} maxLength={80} onChange={(e) => setForm({ ...form, public_name: e.target.value })} />
        </Field>
        <Field label="Headline">
          <Input value={form.headline} maxLength={140} onChange={(e) => setForm({ ...form, headline: e.target.value })} />
        </Field>
        <Field label="Bio">
          <textarea
            className="min-h-28 w-full rounded-2xl border border-white/10 bg-ink-800 px-4 py-3 text-sm outline-none placeholder:text-white/30 focus:border-bronze-500"
            value={form.bio}
            maxLength={1500}
            onChange={(e) => setForm({ ...form, bio: e.target.value })}
          />
        </Field>
        <Field label="Occupation">
          <Input value={form.occupation} maxLength={140} onChange={(e) => setForm({ ...form, occupation: e.target.value })} />
        </Field>
        <Field label="Company">
          <Input value={form.company} maxLength={140} onChange={(e) => setForm({ ...form, company: e.target.value })} />
        </Field>
        <Field label="City">
          <Input value={form.city} maxLength={120} onChange={(e) => setForm({ ...form, city: e.target.value })} />
        </Field>
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-white/45">Gender · optional</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {[
              ["WOMAN", "Woman"],
              ["MAN", "Man"],
              ["NON_BINARY", "Non-binary"],
              ["OTHER", "Other"],
              ["PREFER_NOT", "Prefer not to say"],
            ].map(([id, label]) => (
              <button
                key={id}
                type="button"
                onClick={() => setForm({ ...form, gender: form.gender === id ? "" : id })}
                className={`rounded-full px-3 py-1.5 text-xs ${form.gender === id ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/60"}`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-6">
        <p className="text-xs uppercase tracking-[0.16em] text-white/45">Interests</p>
        <div className="mt-3 flex flex-wrap gap-2">
          {interests.map((item) => {
            const on = selected.includes(item.id);
            return (
              <button
                key={item.id}
                onClick={() =>
                  setSelected((cur) => (on ? cur.filter((id) => id !== item.id) : cur.length >= 12 ? cur : [...cur, item.id]))
                }
                className={`rounded-full px-3 py-1.5 text-xs ${on ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/60"}`}
              >
                {item.label}
              </button>
            );
          })}
        </div>
      </div>

      <Button className="mt-8 w-full" disabled={busy} onClick={() => void save()}>
        Save profile
      </Button>
    </div>
  );
}
