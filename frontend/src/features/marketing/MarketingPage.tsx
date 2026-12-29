import {
  ArrowRight,
  Compass,
  EyeOff,
  HeartHandshake,
  Image,
  Lock,
  MapPin,
  MessageCircle,
  Shield,
  Sparkles,
} from "lucide-react";
import { BOT_URL, BOT_USERNAME, MINI_APP_URL } from "./links";

const FEATURES = [
  {
    icon: Compass,
    title: "Discover with intention",
    body: "Dating, friendship, networking, or meeting new people. Browse nearby or by city, without putting your exact location on display.",
  },
  {
    icon: HeartHandshake,
    title: "Connections stay mutual",
    body: "A request is only a request. People enter your private circle after they accept, so nobody lands in your world uninvited.",
  },
  {
    icon: Image,
    title: "Share without the noise",
    body: "One profile picture. Photo posts are images only. Text posts are short notes. No likes, comments, or public counts.",
  },
  {
    icon: MessageCircle,
    title: "Talk in private",
    body: "Chat with connections inside Nexa. Share an anonymous link when you want a conversation before names are on the table.",
  },
];

const STEPS = [
  {
    n: "01",
    title: "Start the bot",
    body: `Open Telegram and start @${BOT_USERNAME}. That is the only door into Nexa.`,
  },
  {
    n: "02",
    title: "Open the Mini App",
    body: "From the bot, launch Nexa. The full product lives there, not in this browser page.",
  },
  {
    n: "03",
    title: "Choose how you appear",
    body: "Use a real name or a nickname, set your intentions, and decide what stays private.",
  },
];

const PRIVACY = [
  { icon: EyeOff, title: "Telegram stays hidden", body: "Your username is private unless you choose to share it." },
  { icon: Lock, title: "Posts stay close", body: "Photos and texts are visible to you and accepted connections." },
  { icon: MapPin, title: "Location stays approximate", body: "People can find you nearby. They never see exact coordinates." },
  { icon: Shield, title: "Safety is built in", body: "Block, report, and 18+ checks are part of the product, not an afterthought." },
];

export function MarketingPage() {
  return (
    <div className="nexa-site min-h-dvh bg-ink-950 text-sand-50">
      <div className="pointer-events-none fixed inset-0 nexa-site-bg" />

      <header className="sticky top-0 z-30 border-b border-white/5 bg-ink-950/80 backdrop-blur-xl">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4">
          <a href="#top" className="font-display text-2xl tracking-tight text-bronze-400">
            Nexa
          </a>
          <nav className="hidden items-center gap-8 text-sm text-white/55 md:flex">
            <a href="#product" className="hover:text-sand-50">
              Product
            </a>
            <a href="#enter" className="hover:text-sand-50">
              How to enter
            </a>
            <a href="#privacy" className="hover:text-sand-50">
              Privacy
            </a>
          </nav>
          <a
            href={BOT_URL}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 rounded-full bg-bronze-500 px-4 py-2 text-sm font-medium text-ink-950 hover:bg-bronze-400"
          >
            Open Telegram
            <ArrowRight size={16} />
          </a>
        </div>
      </header>

      <main id="top" className="relative">
        <section className="mx-auto grid max-w-6xl items-center gap-12 px-5 pb-20 pt-14 lg:grid-cols-[1.05fr_0.95fr] lg:pt-20">
          <div>
            <p className="inline-flex items-center gap-2 rounded-full border border-bronze-500/25 bg-bronze-500/10 px-3 py-1 text-[11px] uppercase tracking-[0.22em] text-bronze-400">
              <Sparkles size={12} />
              Telegram Mini App · 18+
            </p>
            <h1 className="mt-6 max-w-xl font-display text-5xl leading-[1.05] tracking-tight sm:text-6xl">
              Meet people.
              <span className="block text-bronze-400">Stay in control.</span>
            </h1>
            <p className="mt-6 max-w-lg text-base leading-relaxed text-white/65 sm:text-lg">
              Nexa is a private place for dating, friendship, and networking. Discover people, connect only when both of
              you agree, and share photos and short notes with the circle you choose.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <a
                href={BOT_URL}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center justify-center gap-2 rounded-full bg-bronze-500 px-6 py-3.5 text-sm font-medium text-ink-950 hover:bg-bronze-400"
              >
                Start @{BOT_USERNAME}
                <ArrowRight size={16} />
              </a>
              <a
                href="#enter"
                className="inline-flex items-center justify-center rounded-full border border-white/10 bg-white/5 px-6 py-3.5 text-sm text-sand-50 hover:bg-white/10"
              >
                How to enter Nexa
              </a>
            </div>
            <p className="mt-5 max-w-md text-sm leading-relaxed text-white/45">
              To use Nexa, start the bot and open it through the Mini App. This website is the introduction. The product
              runs inside Telegram.
            </p>
          </div>

          <HeroPreview />
        </section>

        <section className="border-y border-white/5 bg-ink-900/50">
          <div className="mx-auto grid max-w-6xl gap-6 px-5 py-8 sm:grid-cols-3">
            {[
              ["Private by default", "Your Telegram identity is not the product."],
              ["Mutual, not public", "No follower counts. No open comment threads."],
              ["Built for adults", "Nexa is 18+ and designed around consent."],
            ].map(([title, body]) => (
              <div key={title}>
                <p className="font-medium text-sand-50">{title}</p>
                <p className="mt-1 text-sm text-white/45">{body}</p>
              </div>
            ))}
          </div>
        </section>

        <section id="product" className="mx-auto max-w-6xl scroll-mt-24 px-5 py-20">
          <p className="text-xs uppercase tracking-[0.22em] text-bronze-400">The product</p>
          <h2 className="mt-3 max-w-2xl font-display text-4xl leading-tight">A quieter social layer, inside the app you already open.</h2>
          <div className="mt-10 grid gap-4 md:grid-cols-2">
            {FEATURES.map((item) => (
              <article key={item.title} className="rounded-[28px] border border-white/10 bg-ink-900/80 p-6 shadow-card">
                <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-bronze-500/15 text-bronze-400">
                  <item.icon size={20} />
                </div>
                <h3 className="mt-5 font-display text-2xl">{item.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-white/55">{item.body}</p>
              </article>
            ))}
          </div>
        </section>

        <section id="enter" className="scroll-mt-24 border-y border-white/5 bg-ink-900/40">
          <div className="mx-auto max-w-6xl px-5 py-20">
            <p className="text-xs uppercase tracking-[0.22em] text-bronze-400">How to enter</p>
            <h2 className="mt-3 max-w-2xl font-display text-4xl leading-tight">Nexa opens from Telegram, not from a browser login.</h2>
            <p className="mt-4 max-w-2xl text-white/55">
              Start <span className="text-sand-50">@{BOT_USERNAME}</span>, then open the Mini App. That is the full path
              in.
            </p>
            <div className="mt-10 grid gap-4 lg:grid-cols-3">
              {STEPS.map((step) => (
                <article key={step.n} className="rounded-[28px] border border-white/10 bg-ink-950/70 p-6">
                  <p className="font-display text-3xl text-bronze-400">{step.n}</p>
                  <h3 className="mt-4 text-lg font-medium">{step.title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-white/55">{step.body}</p>
                </article>
              ))}
            </div>
            <div className="mt-8 flex flex-col gap-3 rounded-[28px] border border-bronze-500/20 bg-bronze-500/10 p-6 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="font-medium">Bot link</p>
                <a href={BOT_URL} target="_blank" rel="noreferrer" className="mt-1 block text-bronze-400 hover:text-bronze-400">
                  {BOT_URL.replace("https://", "")}
                </a>
              </div>
              <div className="flex flex-col gap-2 sm:flex-row">
                <a
                  href={BOT_URL}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center justify-center rounded-full bg-bronze-500 px-5 py-3 text-sm font-medium text-ink-950 hover:bg-bronze-400"
                >
                  Start the bot
                </a>
                <a
                  href={MINI_APP_URL}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center justify-center rounded-full border border-white/10 bg-ink-950/40 px-5 py-3 text-sm hover:bg-white/10"
                >
                  Open the Mini App
                </a>
              </div>
            </div>
          </div>
        </section>

        <section id="privacy" className="mx-auto max-w-6xl scroll-mt-24 px-5 py-20">
          <p className="text-xs uppercase tracking-[0.22em] text-bronze-400">Privacy</p>
          <h2 className="mt-3 max-w-2xl font-display text-4xl leading-tight">You decide what people see, and when.</h2>
          <div className="mt-10 grid gap-4 sm:grid-cols-2">
            {PRIVACY.map((item) => (
              <article key={item.title} className="flex gap-4 rounded-[28px] border border-white/10 bg-ink-900/70 p-5">
                <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-white/5 text-bronze-400">
                  <item.icon size={20} />
                </div>
                <div>
                  <h3 className="font-medium">{item.title}</h3>
                  <p className="mt-1 text-sm leading-relaxed text-white/55">{item.body}</p>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="px-5 pb-24">
          <div className="mx-auto max-w-6xl overflow-hidden rounded-[36px] border border-white/10 bg-gradient-to-br from-ink-800 via-ink-900 to-ink-950 px-6 py-14 text-center sm:px-12">
            <p className="text-xs uppercase tracking-[0.22em] text-bronze-400">Ready when you are</p>
            <h2 className="mx-auto mt-4 max-w-2xl font-display text-4xl leading-tight sm:text-5xl">
              Start the bot. Open the Mini App. Meet on your terms.
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-white/55">
              Nexa does not run as a normal website login. Open Telegram, start @{BOT_USERNAME}, then launch the Mini App.
            </p>
            <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
              <a
                href={BOT_URL}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-2 rounded-full bg-bronze-500 px-6 py-3.5 text-sm font-medium text-ink-950 hover:bg-bronze-400"
              >
                Start @{BOT_USERNAME}
                <ArrowRight size={16} />
              </a>
              <a
                href={MINI_APP_URL}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center rounded-full border border-white/10 bg-white/5 px-6 py-3.5 text-sm hover:bg-white/10"
              >
                Open Mini App
              </a>
            </div>
          </div>
        </section>
      </main>

      <footer className="relative border-t border-white/5 px-5 py-8">
        <div className="mx-auto flex max-w-6xl flex-col gap-3 text-sm text-white/40 sm:flex-row sm:items-center sm:justify-between">
          <p>Nexa · Private social discovery · 18+</p>
          <a href={BOT_URL} target="_blank" rel="noreferrer" className="text-bronze-400 hover:text-bronze-400">
            @{BOT_USERNAME}
          </a>
        </div>
      </footer>

      <div className="fixed inset-x-0 bottom-0 z-30 border-t border-white/10 bg-ink-950/95 p-3 backdrop-blur md:hidden">
        <a
          href={BOT_URL}
          target="_blank"
          rel="noreferrer"
          className="flex w-full items-center justify-center gap-2 rounded-full bg-bronze-500 py-3.5 text-sm font-medium text-ink-950"
        >
          Start @{BOT_USERNAME}
          <ArrowRight size={16} />
        </a>
      </div>
    </div>
  );
}

function HeroPreview() {
  return (
    <div className="relative mx-auto w-full max-w-md overflow-hidden">
      <div className="absolute -left-8 top-10 h-40 w-40 rounded-full bg-bronze-500/20 blur-3xl" />
      <div className="absolute -right-6 bottom-8 h-40 w-40 rounded-full bg-sage-500/20 blur-3xl" />
      <div className="relative overflow-hidden rounded-[36px] border border-white/10 bg-ink-900 shadow-card">
        <div className="flex items-center justify-between border-b border-white/5 px-5 py-4">
          <div>
            <p className="text-[10px] uppercase tracking-[0.2em] text-bronze-400">Explore</p>
            <p className="font-display text-2xl">Tonight, nearby</p>
          </div>
          <span className="rounded-full bg-white/5 px-3 py-1 text-[11px] text-white/50">City</span>
        </div>
        <div className="p-4">
          <div className="card-photo relative overflow-hidden rounded-[28px] p-5">
            <div className="flex h-56 items-end rounded-[22px] bg-gradient-to-br from-bronze-500/30 via-ink-800 to-ink-950 p-4">
              <div>
                <p className="font-display text-3xl">Leila, 26</p>
                <p className="mt-1 text-sm text-white/60">Books, film, too much coffee</p>
                <p className="mt-2 text-xs text-white/40">Friendship · Tehran</p>
              </div>
            </div>
            <div className="mt-4 flex gap-2">
              <div className="flex-1 rounded-full border border-white/10 py-2.5 text-center text-sm text-white/60">Skip</div>
              <div className="flex-1 rounded-full bg-bronze-500 py-2.5 text-center text-sm font-medium text-ink-950">Connect</div>
            </div>
          </div>
          <div className="mt-4 grid grid-cols-3 gap-2">
            {["Photo", "Text", "Private"].map((label) => (
              <div key={label} className="rounded-2xl bg-ink-800 px-3 py-3 text-center text-[11px] uppercase tracking-[0.16em] text-white/40">
                {label}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
