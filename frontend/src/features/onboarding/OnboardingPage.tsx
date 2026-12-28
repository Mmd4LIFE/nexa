import { useState } from "react";
import { toast } from "sonner";
import { Button, Field, Input, Screen } from "@/components/ui";
import { api } from "@/lib/api";
import { useStore } from "@/store";
import type { Me } from "@/types";

const INTENTIONS = [
  { id: "DATING", label: "Dating" },
  { id: "FRIENDSHIP", label: "Friendship" },
  { id: "NETWORKING", label: "Networking" },
  { id: "MEETING_NEW_PEOPLE", label: "Meeting people" },
];

export function OnboardingPage() {
  const setMe = useStore((s) => s.setMe);
  const [step, setStep] = useState(0);
  const [form, setForm] = useState({
    identity_type: "NICKNAME",
    public_name: "",
    birth_date: "",
    gender: "",
    headline: "",
    city: "",
    occupation: "",
    intentions: ["FRIENDSHIP"] as string[],
    discovery_mode: "CITY",
  });

  const steps = ["Welcome", "Eligibility", "Identity", "Details", "Intentions", "Preview"];

  async function finish() {
    try {
      const me = await api.post<Me>("/api/v1/auth/onboarding", {
        ...form,
        gender: form.gender || null,
        min_age: 18,
        max_age: 45,
        max_distance_km: 40,
      });
      setMe(me);
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not complete onboarding");
    }
  }

  return (
    <Screen>
      <p className="text-xs uppercase tracking-[0.2em] text-white/40">
        {step + 1} / {steps.length} · {steps[step]}
      </p>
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
            <Input value={form.public_name} onChange={(e) => setForm({ ...form, public_name: e.target.value })} />
          </Field>
        </div>
      )}
      {step === 3 && (
        <div className="mt-8 space-y-4">
          <h2 className="font-display text-3xl">A little more about you</h2>
          <Field label="Date of birth">
            <Input type="date" value={form.birth_date} onChange={(e) => setForm({ ...form, birth_date: e.target.value })} />
          </Field>
          <Field label="Headline">
            <Input value={form.headline} onChange={(e) => setForm({ ...form, headline: e.target.value })} placeholder="Designer · Tehran" />
          </Field>
          <Field label="City">
            <Input value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
          </Field>
          <Field label="Occupation">
            <Input value={form.occupation} onChange={(e) => setForm({ ...form, occupation: e.target.value })} />
          </Field>
        </div>
      )}
      {step === 4 && (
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
        </div>
      )}
      {step === 5 && (
        <div className="mt-8 rounded-3xl border border-white/10 bg-ink-900 p-6">
          <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Preview</p>
          <h2 className="mt-3 font-display text-3xl">{form.public_name || "Your name"}</h2>
          <p className="text-white/60">{form.headline || "Add a headline"}</p>
          <p className="mt-2 text-sm text-white/40">{form.city} · {form.intentions.join(" · ")}</p>
        </div>
      )}
      <div className="mt-10 flex gap-3">
        {step > 0 && (
          <Button variant="ghost" onClick={() => setStep(step - 1)}>
            Back
          </Button>
        )}
        <Button className="flex-1" onClick={() => (step === steps.length - 1 ? finish() : setStep(step + 1))}>
          {step === steps.length - 1 ? "Enter Nexa" : "Next"}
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
