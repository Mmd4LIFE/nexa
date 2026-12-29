import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { api } from "@/lib/api";
import { subscribeRealtime, type RealtimeEvent } from "@/lib/realtime";
import { haptic } from "@/lib/telegram";
import { useStore } from "@/store";

const PREVIEW = 42;
const BANNER_MS = 4500;

function clip(text: string, n = PREVIEW) {
  const t = text.replace(/\s+/g, " ").trim();
  if (t.length <= n) return t;
  return `${t.slice(0, n).trimEnd()}…`;
}

function hrefFor(data: RealtimeEvent): string | null {
  if (data.href) return data.href;
  if (data.conversation_id) return `/app/chats/${data.conversation_id}`;
  if (data.session_id) return `/app/anonymous/${data.session_id}`;
  return null;
}

function viewingThread(path: string, href: string | null) {
  if (!href) return false;
  return path === href || path.startsWith(`${href}/`);
}

function labelFor(data: RealtimeEvent): { title: string; body: string } {
  const nested = data.message?.body;
  const body = clip(data.body || nested || "New message");
  if (data.notice_type === "ANONYMOUS_MESSAGE" || data.type === "anonymous_message") {
    return { title: "Anonymous", body: clip(data.body || nested || "New anonymous message") };
  }
  if (data.notice_type === "NORMAL_MESSAGE" || data.type === "message") {
    return { title: clip(data.title || "New message", 22), body };
  }
  return { title: clip(data.title || "Nexa", 22), body: clip(data.body || nested || "New notification") };
}

function isBannerEvent(data: RealtimeEvent) {
  if (!data.type || data.type === "typing" || data.type === "read" || data.type === "pong") return false;
  return data.type === "notice" || data.type === "message" || data.type === "anonymous_message";
}

export function InAppNotice() {
  const me = useStore((s) => s.me);
  const setUnread = useStore((s) => s.setUnread);
  const location = useLocation();
  const navigate = useNavigate();
  const [notice, setNotice] = useState<{ title: string; body: string; href: string | null } | null>(null);
  const pathRef = useRef(location.pathname);
  pathRef.current = location.pathname;
  const hideRef = useRef(0);
  const lastRef = useRef<{ href: string | null; at: number }>({ href: null, at: 0 });

  useEffect(() => {
    if (notice && viewingThread(location.pathname, notice.href)) setNotice(null);
  }, [location.pathname, notice]);

  useEffect(() => {
    if (!me?.onboarding_completed) return;
    let closed = false;

    async function refreshUnread() {
      try {
        const [chats, anon] = await Promise.all([
          api.get<{ conversations: { unread_count: number }[] }>("/api/v1/conversations/"),
          api.get<{ sessions: { unread_count: number }[] }>("/api/v1/anonymous/inbox"),
        ]);
        const n =
          chats.conversations.reduce((sum, c) => sum + (c.unread_count || 0), 0) +
          anon.sessions.reduce((sum, s) => sum + (s.unread_count || 0), 0);
        setUnread(n);
      } catch {
        /* ignore */
      }
    }

    refreshUnread();
    const unsub = subscribeRealtime((data) => {
      if (closed) return;
      if (!isBannerEvent(data)) {
        if (data.type === "message" || data.type === "anonymous_message") refreshUnread();
        return;
      }
      const href = hrefFor(data);
      if (viewingThread(pathRef.current, href)) {
        refreshUnread();
        return;
      }
      const now = Date.now();
      if (data.type !== "notice" && href && lastRef.current.href === href && now - lastRef.current.at < 2500) {
        refreshUnread();
        return;
      }
      lastRef.current = { href, at: now };
      setNotice({ ...labelFor(data), href });
      haptic("light");
      refreshUnread();
      window.clearTimeout(hideRef.current);
      hideRef.current = window.setTimeout(() => setNotice(null), BANNER_MS);
    });

    return () => {
      closed = true;
      window.clearTimeout(hideRef.current);
      unsub();
    };
  }, [me?.onboarding_completed, setUnread]);

  if (!notice) return null;

  return (
    <div
      className="pointer-events-none fixed left-0 right-0 z-[200] flex justify-center px-3"
      style={{ top: "max(8px, env(safe-area-inset-top, 0px))" }}
    >
      <button
        type="button"
        className="nexa-notice pointer-events-auto flex w-[min(100%,21.5rem)] items-center gap-2.5 rounded-[18px] border border-white/12 bg-[#1c1c1e]/92 px-2.5 py-1.5 text-left shadow-[0_10px_40px_rgba(0,0,0,0.45)] backdrop-blur-xl"
        onClick={() => {
          const href = notice.href;
          setNotice(null);
          if (href) navigate(href);
        }}
      >
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-[10px] bg-bronze-500 text-[13px] font-semibold text-ink-950">
          {(notice.title || "N").slice(0, 1)}
        </div>
        <div className="min-w-0 flex-1 leading-tight">
          <div className="flex items-baseline justify-between gap-2">
            <p className="truncate text-[12px] font-semibold tracking-tight text-white">{notice.title}</p>
            <span className="shrink-0 text-[10px] text-white/35">now</span>
          </div>
          <p className="mt-0.5 truncate text-[11px] text-white/55">{notice.body}</p>
        </div>
      </button>
    </div>
  );
}
