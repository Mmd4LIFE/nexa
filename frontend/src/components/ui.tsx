import { cn } from "@/lib/cn";
import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode } from "react";

export function Button({
  className,
  variant = "primary",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "ghost" | "danger" | "soft" }) {
  return (
    <button
      className={cn(
        "inline-flex items-center justify-center rounded-full px-5 py-3 text-sm font-semibold tracking-[-0.01em] transition disabled:opacity-40",
        variant === "primary" && "bg-bronze-500 text-ink-950 hover:bg-bronze-400",
        variant === "ghost" && "border border-white/10 bg-white/5 text-sand-50 hover:bg-white/10",
        variant === "soft" && "bg-sage-500/20 text-sage-400 hover:bg-sage-500/30",
        variant === "danger" && "bg-red-500/20 text-red-300 hover:bg-red-500/30",
        className
      )}
      {...props}
    />
  );
}

export function Input({ className, ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn(
        "w-full rounded-2xl border border-white/10 bg-ink-800 px-4 py-3 text-sm outline-none placeholder:text-white/30 focus:border-bronze-500",
        className
      )}
      {...props}
    />
  );
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block space-y-2">
      <span className="text-xs uppercase tracking-[0.16em] text-white/45">{label}</span>
      {children}
    </label>
  );
}

export function Screen({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={cn("mx-auto min-h-dvh w-full max-w-lg px-4 pb-28 pt-6", className)}>{children}</div>;
}

export function Avatar({ src, name, className }: { src?: string | null; name?: string | null; className?: string }) {
  return (
    <div className={cn("overflow-hidden rounded-full bg-ink-700", className)}>
      {src ? (
        <img src={src} alt={name || ""} className="h-full w-full object-cover" />
      ) : (
        <div className="flex h-full w-full items-center justify-center text-bronze-400">
          {(name || "N").slice(0, 1)}
        </div>
      )}
    </div>
  );
}
