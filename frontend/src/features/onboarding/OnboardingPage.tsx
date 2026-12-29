import { Camera } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Avatar, Button, Field, Input, Screen } from "@/components/ui";
import { api } from "@/lib/api";
import { MAX_UPLOAD_BYTES, prepareImage } from "@/lib/image";
import { useStore } from "@/store";
import type { Me } from "@/types";

const INTENTIONS = [
  { id: "DATING", label: "Dating" },
  { id: "FRIENDSHIP", label: "Friendship" },
  { id: "NETWORKING", label: "Networking" },
  { id: "MEETING_NEW_PEOPLE", label: "Meeting people" },
];

const GENDERS = [
  { id: "WOMAN", label: "Woman" },
  { id: "MAN", label: "Man" },
  { id: "NON_BINARY", label: "Non-binary" },
  { id: "OTHER", label: "Other" },
  { id: "PREFER_NOT", label: "Prefer not to say" },
];

type Interest = { id: string; slug: string; label: string };

export function OnboardingPage() {
  const setMe = useStore((s) => s.setMe);
  const me = useStore((s) => s.me);
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [busy, setBusy] = useState(false);
  const [photoUrl, setPhotoUrl] = useState<string | null>(me?.photo_url || null);
  const [interests, setInterests] = useState<Interest[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [form, setForm] = useState({
    identity_type: "NICKNAME",
    public_name: "",
    birth_date: "",
    gender: "",
    headline: "",
    bio: "",
    city: "",
    occupation: "",
    intentions: ["FRIENDSHIP"] as string[],
    discovery_mode: "CITY",
  });

  const steps = ["Welcome", "Eligibility", "Identity", "Photo", "Details", "Interests", "Intentions", "Preview"];

  useEffect(() => {
    api
      .get<{ interests: Interest[] }>("/api/v1/profiles/interests")
      .then((data) => setInterests(data.interests))
      .catch(() => undefined);
  }, []);

  function canAdvance() {
    if (step === 2 && form.public_name.trim().length < 2) {
      toast.error("Enter a public name");
      return false;
    }
    if (step === 4 && !form.birth_date) {
      toast.error("Enter your date of birth");
      return false;
    }
    if (step === 6 && form.intentions.length === 0) {
      toast.error("Choose at least one intention");
      return false;
    }
    return true;
  }

  async function upload(file: File) {
    try {
      if (file.size > MAX_UPLOAD_BYTES) throw new Error("Image must be under 5 MB");
      const blob = await prepareImage(file);
      const body = new FormData();
      body.append("file", blob, "photo.jpg");
      const media = await api.post<{ url: string | null; thumb_url: string | null }>("/api/v1/profiles/media", body);
      setPhotoUrl(media.thumb_url || media.url);
      toast.success("Photo added");
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Upload failed");
    }
  }

  async function finish() {
    if (!form.public_name.trim() || !form.birth_date) {
      toast.error("Name and date of birth are required");
      setStep(form.public_name.trim() ? 4 : 2);
      return;
    }
    setBusy(true);
    try {
      const next = await api.post<Me>("/api/v1/auth/onboarding", {
        identity_type: form.identity_type,
        public_name: form.public_name.trim(),
        birth_date: form.birth_date,
        gender: form.gender || null,
        headline: form.headline || null,
        bio: form.bio || null,
        occupation: form.occupation || null,
        city: form.city || null,
        intentions: form.intentions,
        discovery_mode: form.discovery_mode,
        min_age: 18,
        max_age: 45,
        max_distance_km: 40,
      });
      if (selected.length) {
        await api.put("/api/v1/profiles/me/interests", { interest_ids: selected });
      }
      setMe({ ...next, photo_url: photoUrl || next.photo_url });
      navigate("/app/home", { replace: true });
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not complete onboarding");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Screen>
      <p className="text-xs uppercase tracking-[0.2em] text-white/40">
        {step + 1} / {steps.length} · {steps[step]}
      </p>
      <div className="mt-3 h-1 overflow-hidden rounded-full bg-white/10">
        <div className="h-full rounded-full bg-bronze-500" style={{ width: `${((step + 1) / steps.length) * 100}%` }} />
      </div>

      {step === 0 && (
        <Block title="A private place to meet people">
          <p className="text-white/60">You choose how you appear, who sees your photos, and when to reveal yourself.</p>
        </Block>
      )}
      {step === 1 && (
        <Block title="Nexa is 18+">
          <p className="text-white/60">By continuing you confirm you are at least 18 and accept the terms and privacy policy.</p>
        </Block>
      )}
      {step === 2 && (
        <div className="mt-8 space-y-4">
          <h2 className="font-display text-3xl">How should people know you?</h2>
          <div className="grid grid-cols-2 gap-3">
            {["REAL_NAME", "NICKNAME"].map((id) => (
              <button
                key={id}
                onClick={() => setForm({ ...form, identity_type: id })}
                className={`rounded-3xl border p-4 text-left ${form.identity_type === id ? "border-bronze-500 bg-bronze-500/10" : "border-white/10"}`}
              >
                <div className="font-medium">{id === "REAL_NAME" ? "Real name" : "Nickname"}</div>
                <div className="mt-1 text-xs text-white/50">{id === "REAL_NAME" ? "Your chosen legal-style name" : "A public alias"}</div>
              </button>
            ))}
          </div>
          <Field label="Public name">
            <Input maxLength={80} value={form.public_name} onChange={(e) => setForm({ ...form, public_name: e.target.value.slice(0, 80) })} />
          </Field>
        </div>
      )}
      {step === 3 && (
        <div className="mt-8">
          <h2 className="font-display text-3xl">Add one profile picture</h2>
          <p className="mt-2 text-sm text-white/50">Optional now. You can add it later. JPEG, PNG, or WebP · max 5 MB.</p>
          <div className="mt-8 flex flex-col items-center">
            <label className="relative cursor-pointer">
              <Avatar src={photoUrl} name={form.public_name} className="h-28 w-28 text-3xl ring-2 ring-bronze-500/40" />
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
          </div>
        </div>
      )}
      {step === 4 && (
        <div className="mt-8 space-y-4">
          <h2 className="font-display text-3xl">A little more about you</h2>
          <Field label="Date of birth">
            <Input type="date" value={form.birth_date} onChange={(e) => setForm({ ...form, birth_date: e.target.value })} />
          </Field>
          <div>
            <p className="text-xs uppercase tracking-[0.16em] text-white/45">Gender · optional</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {GENDERS.map((item) => (
                <button
                  key={item.id}
                  onClick={() => setForm({ ...form, gender: form.gender === item.id ? "" : item.id })}
                  className={`rounded-full px-3 py-1.5 text-xs ${form.gender === item.id ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/70"}`}
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>
          <Field label="Headline">
            <Input maxLength={140} value={form.headline} onChange={(e) => setForm({ ...form, headline: e.target.value.slice(0, 140) })} placeholder="Designer · Tehran" />
          </Field>
          <Field label="City">
            <Input maxLength={120} value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value.slice(0, 120) })} />
          </Field>
          <Field label="Occupation">
            <Input maxLength={140} value={form.occupation} onChange={(e) => setForm({ ...form, occupation: e.target.value.slice(0, 140) })} />
          </Field>
          <Field label="Bio">
            <textarea
              className="min-h-24 w-full rounded-2xl border border-white/10 bg-ink-800 px-4 py-3 text-sm outline-none placeholder:text-white/30 focus:border-bronze-500"
              maxLength={1500}
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value.slice(0, 1500) })}
              placeholder="A few quiet lines about you"
            />
          </Field>
        </div>
      )}
      {step === 5 && (
        <div className="mt-8">
          <h2 className="font-display text-3xl">What are you into?</h2>
          <p className="mt-2 text-sm text-white/50">Optional. Choose up to 12.</p>
          <div className="mt-5 flex flex-wrap gap-2">
            {interests.map((item) => {
              const on = selected.includes(item.id);
              return (
                <button
                  key={item.id}
                  onClick={() => setSelected((cur) => (on ? cur.filter((id) => id !== item.id) : cur.length >= 12 ? cur : [...cur, item.id]))}
                  className={`rounded-full px-3 py-1.5 text-xs ${on ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/70"}`}
                >
                  {item.label}
                </button>
              );
            })}
          </div>
        </div>
      )}
      {step === 6 && (
        <div className="mt-8 space-y-4">
          <h2 className="font-display text-3xl">What are you open to?</h2>
          <div className="flex flex-wrap gap-2">
            {INTENTIONS.map((item) => {
              const on = form.intentions.includes(item.id);
              return (
                <button
                  key={item.id}
                  onClick={() =>
                    setForm({
                      ...form,
                      intentions: on ? form.intentions.filter((x) => x !== item.id) : [...form.intentions, item.id],
                    })
                  }
                  className={`rounded-full px-4 py-2 text-sm ${on ? "bg-bronze-500 text-ink-950" : "bg-ink-800 text-white/70"}`}
                >
                  {item.label}
                </button>
              );
            })}
          </div>
          <Field label="Discovery">
            <select
              className="w-full rounded-2xl border border-white/10 bg-ink-800 px-4 py-3 text-sm"
              value={form.discovery_mode}
              onChange={(e) => setForm({ ...form, discovery_mode: e.target.value })}
            >
              <option value="CITY">City</option>
              <option value="GPS">Nearby</option>
            </select>
          </Field>
        </div>
      )}
      {step === 7 && (
        <div className="mt-8 overflow-hidden rounded-[28px] border border-white/10 bg-ink-900">
          <div className="card-photo flex h-56 items-end p-5">
            <div className="flex items-end gap-3">
              <Avatar src={photoUrl} name={form.public_name} className="h-16 w-16 text-xl" />
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Preview</p>
                <h2 className="mt-1 font-display text-3xl">{form.public_name || "Your name"}</h2>
                <p className="text-white/60">{form.headline || "Add a headline"}</p>
              </div>
            </div>
          </div>
          <p className="px-5 py-4 text-sm text-white/40">
            {form.city || "City"} · {form.intentions.map((id) => INTENTIONS.find((item) => item.id === id)?.label || id).join(" · ")}
          </p>
        </div>
      )}
      <div className="mt-10 flex gap-3">
        {step > 0 && (
          <Button variant="ghost" onClick={() => setStep(step - 1)}>
            Back
          </Button>
        )}
        <Button
          className="flex-1"
          disabled={busy}
          onClick={() => {
            if (step === steps.length - 1) {
              void finish();
              return;
            }
            if (canAdvance()) setStep(step + 1);
          }}
        >
          {busy ? "Entering…" : step === steps.length - 1 ? "Enter Nexa" : step === 3 && !photoUrl ? "Skip for now" : "Next"}
        </Button>
      </div>
    </Screen>
  );
}

function Block({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="mt-10 space-y-4">
      <h2 className="font-display text-4xl">{title}</h2>
      {children}
    </div>
  );
}
