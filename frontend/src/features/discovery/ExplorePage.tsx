import { motion, useMotionValue, useTransform } from "framer-motion";
import { Flag, SkipForward, UserPlus, X } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { toast } from "sonner";
import { Button, Screen } from "@/components/ui";
import { profilePath } from "@/features/profile/profilePath";
import { api } from "@/lib/api";
import { haptic } from "@/lib/telegram";
import type { PersonCard } from "@/types";
import { useStore } from "@/store";

export function ExplorePage() {
  const me = useStore((s) => s.me);
  const [people, setPeople] = useState<PersonCard[]>([]);
  const [filters, setFilters] = useState(false);

  async function load() {
    const data = await api.get<{ people: PersonCard[] }>("/api/v1/discovery/people");
    setPeople(data.people);
  }

  useEffect(() => {
    load().catch(() => toast.error("Discovery is unavailable"));
  }, []);

  async function act(targetId: string, action: "SKIP" | "CONNECT") {
    haptic("light");
    if (action === "CONNECT") {
      await api.post("/api/v1/connections/requests", { user_id: targetId });
      toast.success("Request sent");
    } else {
      await api.post("/api/v1/discovery/actions", { target_id: targetId, action: "SKIP" });
    }
    setPeople((p) => p.filter((x) => x.id !== targetId));
  }

  const card = people[0];

  return (
    <Screen>
      <div className="mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Explore</p>
          <h1 className="font-display text-3xl">People nearby</h1>
        </div>
        <Button variant="ghost" className="px-3 py-2 text-xs" onClick={() => setFilters(true)}>
          Filters
        </Button>
      </div>
      {!card && (
        <div className="rounded-3xl border border-white/10 bg-ink-900 p-8 text-center text-white/60">
          No more people match your current filters. Try city mode, widen age range, or check back later.
        </div>
      )}
      {card && (
        <DiscoverCard
          person={card}
          profileTo={profilePath(card.id, me?.id)}
          onSkip={() => act(card.id, "SKIP")}
          onConnect={() => act(card.id, "CONNECT")}
        />
      )}
      {filters && me && <Filters prefs={me.preferences} onClose={() => { setFilters(false); load(); }} />}
    </Screen>
  );
}

function DiscoverCard({
  person,
  profileTo,
  onSkip,
  onConnect,
}: {
  person: PersonCard;
  profileTo: string;
  onSkip: () => void;
  onConnect: () => void;
}) {
  const x = useMotionValue(0);
  const rotate = useTransform(x, [-200, 200], [-12, 12]);

  return (
    <div className="relative">
      <motion.div
        drag="x"
        style={{ x, rotate }}
        dragConstraints={{ left: 0, right: 0 }}
        onDragEnd={(_, info) => {
          if (info.offset.x > 120) onConnect();
          else if (info.offset.x < -120) onSkip();
        }}
        className="overflow-hidden rounded-[32px] bg-ink-800 shadow-card"
      >
        <div className="card-photo relative h-[62vh] min-h-[420px]">
          {person.photo_url ? (
            <img src={person.photo_url} alt="" className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full items-end p-6 font-display text-6xl text-bronze-400">{person.public_name?.[0]}</div>
          )}
          <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/80 to-transparent p-5">
            <h2 className="font-display text-4xl">
              {person.public_name}
              {person.age ? <span className="text-bronze-400">, {person.age}</span> : null}
            </h2>
            <p className="mt-1 text-sand-100">{person.headline || person.occupation}</p>
            <p className="mt-1 text-sm text-white/60">
              {person.city}
              {person.approximate_distance_km != null ? ` · ~${person.approximate_distance_km} km` : ""}
            </p>
            <div className="mt-3 flex flex-wrap gap-2">
              {(person.shared_interests || []).map((t) => (
                <span key={t} className="rounded-full bg-white/10 px-3 py-1 text-xs">
                  {t}
                </span>
              ))}
            </div>
          </div>
        </div>
      </motion.div>
      <div className="mt-5 flex items-center justify-center gap-4">
        <Button variant="ghost" className="h-14 w-14 p-0" onClick={onSkip} aria-label="Skip">
          <X />
        </Button>
        <Button variant="ghost" className="h-12 w-12 p-0" onClick={() => api.post("/api/v1/safety/report", { target_type: "USER", target_id: person.id, reason: "OTHER" }).then(() => toast.success("Reported"))}>
          <Flag size={16} />
        </Button>
        <Button className="h-14 w-14 p-0" onClick={onConnect} aria-label="Connect">
          <UserPlus />
        </Button>
      </div>
      <Link to={profileTo} className="mt-3 block text-center text-sm text-bronze-400">
        View profile
      </Link>
      <p className="mt-2 text-center text-xs text-white/30">Swipe right to connect, left to skip</p>
    </div>
  );
}

function Filters({ prefs, onClose }: { prefs: { min_age: number; max_age: number; max_distance_km: number; discovery_mode: string; city_filter: string | null }; onClose: () => void }) {
  const [form, setForm] = useState(prefs);
  return (
    <div className="fixed inset-0 z-40 bg-black/70 p-4">
      <div className="mx-auto max-w-lg rounded-3xl bg-ink-800 p-5">
        <div className="flex items-center justify-between">
          <h2 className="font-display text-2xl">Discovery</h2>
          <button onClick={onClose}><SkipForward className="hidden" /><X /></button>
        </div>
        <div className="mt-4 space-y-3 text-sm">
          <label className="flex items-center justify-between">Mode
            <select className="rounded-xl bg-ink-950 p-2" value={form.discovery_mode} onChange={(e) => setForm({ ...form, discovery_mode: e.target.value })}>
              <option value="CITY">City</option>
              <option value="GPS">GPS</option>
            </select>
          </label>
          <label className="block">City
            <input className="mt-1 w-full rounded-xl bg-ink-950 p-2" value={form.city_filter || ""} onChange={(e) => setForm({ ...form, city_filter: e.target.value })} />
          </label>
          <label className="block">Age {form.min_age}–{form.max_age}
            <input type="range" min={18} max={80} value={form.max_age} onChange={(e) => setForm({ ...form, max_age: Number(e.target.value) })} className="w-full" />
          </label>
        </div>
        <Button className="mt-5 w-full" onClick={async () => {
          await api.put("/api/v1/discovery/preferences", form);
          if (form.discovery_mode === "GPS" && navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(async (pos) => {
              await api.put("/api/v1/discovery/location", { lat: pos.coords.latitude, lng: pos.coords.longitude, mode: "GPS" });
              onClose();
            }, () => onClose());
          } else {
            await api.put("/api/v1/discovery/location", { city: form.city_filter, mode: "CITY" });
            onClose();
          }
        }}>Save</Button>
      </div>
    </div>
  );
}
