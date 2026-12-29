import { ArrowLeft, Send } from "lucide-react";
import { useEffect, useRef, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { Avatar } from "@/components/ui";
import { dayKey, formatClock, formatDayLabel } from "@/lib/time";

export type BubbleMsg = {
  id: string;
  mine: boolean;
  body: string;
  created_at: string;
  pending?: boolean;
};

export function ChatScreen({ children }: { children: ReactNode }) {
  return <div className="relative mx-auto flex h-dvh w-full max-w-lg flex-col bg-[#0e1621]">{children}</div>;
}

export function ChatHeader({
  backTo,
  avatar,
  avatarFallback,
  title,
  subtitle,
  extra,
  profileTo,
}: {
  backTo?: string;
  avatar?: string | null;
  avatarFallback?: ReactNode;
  title: string;
  subtitle?: string;
  extra?: ReactNode;
  profileTo?: string;
}) {
  return (
    <header className="flex items-center gap-2 border-b border-white/5 bg-[#17212b] px-2 py-2 pt-[max(0.5rem,var(--tg-safe-top))]">
      {backTo ? (
        <Link to={backTo} className="flex h-10 w-10 items-center justify-center text-bronze-400" aria-label="Back">
          <ArrowLeft size={22} />
        </Link>
      ) : (
        <div className="w-1" />
      )}
      {(() => {
        const identity = (
          <>
            {avatarFallback ? (
              <div className="flex h-9 w-9 shrink-0 items-center justify-center overflow-hidden rounded-full bg-[#0e1621] text-bronze-400">
                {avatarFallback}
              </div>
            ) : (
              <Avatar src={avatar} name={title} className="h-9 w-9 shrink-0" />
            )}
            <div className="min-w-0 flex-1">
              <div className="truncate text-[15px] font-medium">{title}</div>
              {subtitle ? <div className="truncate text-xs text-white/45">{subtitle}</div> : null}
            </div>
          </>
        );
        return profileTo ? (
          <Link to={profileTo} className="flex min-w-0 flex-1 items-center gap-2">
            {identity}
          </Link>
        ) : (
          <div className="flex min-w-0 flex-1 items-center gap-2">{identity}</div>
        );
      })()}
      {extra}
    </header>
  );
}

export function ChatBody({
  listRef,
  onScroll,
  children,
}: {
  listRef: { current: HTMLDivElement | null };
  onScroll?: () => void;
  children: ReactNode;
}) {
  return (
    <div
      ref={listRef}
      onScroll={onScroll}
      className="no-scrollbar flex-1 overflow-y-auto px-3 py-3"
      style={{ background: "radial-gradient(120% 80% at 50% 0%, #1b2836 0%, #0e1621 70%)" }}
    >
      {children}
    </div>
  );
}

export function ChatComposer({
  value,
  onChange,
  onSend,
  placeholder = "Message",
  maxLength = 4000,
  disabled,
  onFocus,
}: {
  value: string;
  onChange: (value: string) => void;
  onSend: () => void;
  placeholder?: string;
  maxLength?: number;
  disabled?: boolean;
  onFocus?: () => void;
}) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (!value && textareaRef.current) textareaRef.current.style.height = "auto";
  }, [value]);

  function resize(el: HTMLTextAreaElement) {
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`;
  }

  return (
    <form
      className="flex items-end gap-2 border-t border-white/5 bg-[#17212b] px-3 py-2 pb-[max(0.6rem,var(--tg-safe-bottom))]"
      onSubmit={(e) => {
        e.preventDefault();
        onSend();
      }}
    >
      <textarea
        ref={textareaRef}
        rows={1}
        value={value}
        maxLength={maxLength}
        placeholder={placeholder}
        disabled={disabled}
        onFocus={onFocus}
        onChange={(e) => {
          onChange(e.target.value);
          resize(e.currentTarget);
        }}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            e.stopPropagation();
            (e.currentTarget.form as HTMLFormElement | null)?.requestSubmit();
          }
        }}
        className="max-h-32 min-h-10 flex-1 resize-none rounded-2xl bg-[#0e1621] px-4 py-2.5 text-[15px] outline-none placeholder:text-white/30 disabled:opacity-50"
      />
      <button
        type="submit"
        disabled={disabled || !value.trim()}
        className="flex h-10 w-10 items-center justify-center rounded-full bg-bronze-500 text-ink-950 disabled:opacity-30"
        aria-label="Send"
      >
        <Send size={18} />
      </button>
    </form>
  );
}

export function MessageBubbles({ messages }: { messages: BubbleMsg[] }) {
  const nodes: ReactNode[] = [];
  let lastDay = "";
  messages.forEach((m, i) => {
    const day = dayKey(m.created_at);
    if (day !== lastDay) {
      lastDay = day;
      nodes.push(
        <div key={`d-${day}`} className="my-3 flex justify-center">
          <span className="rounded-full bg-black/30 px-3 py-1 text-[11px] text-white/70">{formatDayLabel(m.created_at)}</span>
        </div>,
      );
    }
    const prev = messages[i - 1];
    const next = messages[i + 1];
    const samePrev = prev && prev.mine === m.mine && dayKey(prev.created_at) === day;
    const sameNext = next && next.mine === m.mine && dayKey(next.created_at) === day;
    nodes.push(
      <div key={m.id} className={`flex ${m.mine ? "justify-end" : "justify-start"} ${samePrev ? "mt-0.5" : "mt-2"}`}>
        <div
          className={`max-w-[82%] px-3 py-1.5 text-[15px] leading-snug ${
            m.mine
              ? `bg-bronze-500 text-ink-950 ${sameNext ? "rounded-2xl rounded-br-md" : "rounded-2xl rounded-br-sm"}`
              : `bg-[#182533] text-sand-50 ${sameNext ? "rounded-2xl rounded-bl-md" : "rounded-2xl rounded-bl-sm"}`
          } ${m.pending ? "opacity-70" : ""}`}
        >
          <span className="whitespace-pre-wrap break-words">{m.body}</span>
          <span className={`ml-2 inline-block translate-y-0.5 text-[10px] ${m.mine ? "text-ink-950/55" : "text-white/35"}`}>
            {formatClock(new Date(m.created_at))}
          </span>
        </div>
      </div>,
    );
  });
  return <>{nodes}</>;
}

export function SystemNote({ children }: { children: ReactNode }) {
  return (
    <div className="my-3 flex justify-center">
      <span className="max-w-[90%] rounded-2xl bg-black/30 px-3 py-2 text-center text-[12px] leading-relaxed text-white/60">
        {children}
      </span>
    </div>
  );
}

export function scrollChatToBottom(el: HTMLDivElement | null) {
  if (el) el.scrollTop = el.scrollHeight;
}
