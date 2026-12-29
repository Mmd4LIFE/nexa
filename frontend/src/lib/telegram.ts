declare global {
  interface Window {
    Telegram?: {
      WebApp: {
        ready: () => void;
        expand: () => void;
        initData: string;
        initDataUnsafe: { user?: { id: number; first_name?: string; username?: string }; start_param?: string };
        colorScheme?: string;
        setHeaderColor: (c: string) => void;
        setBackgroundColor: (c: string) => void;
        HapticFeedback?: { impactOccurred: (s: string) => void };
        openTelegramLink?: (url: string) => void;
        showAlert?: (m: string) => void;
      };
    };
  }
}

export function getTelegram() {
  return window.Telegram?.WebApp;
}

export function bootTelegram() {
  const tg = getTelegram();
  if (!tg) return;
  tg.ready();
  tg.expand();
  tg.setHeaderColor("#07080C");
  tg.setBackgroundColor("#07080C");
}

export function telegramInitData() {
  return getTelegram()?.initData || "";
}

export function isInsideTelegram() {
  return Boolean(telegramInitData());
}

const DEEP_KEY = "nexa_start";
const USED_KEY = "nexa_start_used";

export function pathFromStartParam(start: string | undefined | null): string | null {
  if (!start) return null;
  if (start.startsWith("anon_")) return `/app/anonymous/${start.slice(5)}`;
  if (start.startsWith("chat_")) return `/app/chats/${start.slice(5)}`;
  if (start === "network") return "/app/network";
  if (start === "chats") return "/app/chats";
  if (start === "home") return "/app/home";
  if (start.length >= 16) return `/a/${encodeURIComponent(start)}`;
  return null;
}

function rawStartParam(search?: string): string | null {
  const params = new URLSearchParams(search ?? (typeof window !== "undefined" ? window.location.search : ""));
  return (
    getTelegram()?.initDataUnsafe?.start_param ||
    params.get("tgWebAppStartParam") ||
    params.get("startapp") ||
    params.get("start")
  );
}

export function rememberPath(pathname: string, search = "") {
  try {
    if (pathname.startsWith("/app/") || pathname.startsWith("/a/")) {
      sessionStorage.setItem(DEEP_KEY, `${pathname}${search}`);
    }
  } catch {
    /* private mode */
  }
}

export function peekDeepLink(): string | null {
  try {
    const raw = rawStartParam();
    if (raw && sessionStorage.getItem(USED_KEY) !== raw) {
      const dest = pathFromStartParam(raw);
      if (dest) sessionStorage.setItem(DEEP_KEY, dest);
    }
    return sessionStorage.getItem(DEEP_KEY);
  } catch {
    return null;
  }
}

export function consumeDeepLink(): string | null {
  try {
    const dest = peekDeepLink();
    const raw = rawStartParam();
    if (raw) sessionStorage.setItem(USED_KEY, raw);
    sessionStorage.removeItem(DEEP_KEY);
    return dest;
  } catch {
    return null;
  }
}

export function haptic(kind: "light" | "medium" | "heavy" = "light") {
  getTelegram()?.HapticFeedback?.impactOccurred(kind);
}
