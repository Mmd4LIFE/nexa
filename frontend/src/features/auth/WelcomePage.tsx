import { useState } from "react";
import { toast } from "sonner";
import { Button, Screen } from "@/components/ui";
import { api, setToken } from "@/lib/api";
import { telegramInitData } from "@/lib/telegram";
import { useStore } from "@/store";
import type { Me } from "@/types";

export function WelcomePage() {
  const setMe = useStore((s) => s.setMe);
  const [busy, setBusy] = useState(false);

  async function enter() {
    setBusy(true);
    try {
      const res = await api.post<{ token: string; user: Me }>("/api/v1/auth/telegram", {
        init_data: telegramInitData(),
      });
      setToken(res.token);
      setMe(res.user);
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not sign in");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Screen className="flex flex-col justify-end">
      <div className="mb-auto pt-16">
        <p className="text-xs uppercase tracking-[0.3em] text-bronze-400">Private social discovery</p>
        <h1 className="mt-4 font-display text-5xl leading-tight">Meet people. Stay in control.</h1>
        <p className="mt-4 max-w-sm text-white/60">
          Dating, friendship, and networking — with private photos, mutual connections, and anonymous messages when you
          want them.
        </p>
      </div>
      <Button onClick={enter} disabled={busy} className="w-full">
        {busy ? "Connecting…" : "Continue"}
      </Button>
      <p className="mt-4 text-center text-xs text-white/35">18+ only. Telegram identity stays private by default.</p>
    </Screen>
  );
}
