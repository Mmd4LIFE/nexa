declare global {
  interface Window {
    Telegram?: {
      WebApp: {
        ready: () => void;
        expand: () => void;
        initData: string;
        initDataUnsafe: { user?: { id: number; first_name?: string; username?: string } };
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
  tg.setHeaderColor("#0B0C10");
  tg.setBackgroundColor("#0B0C10");
}

export function telegramInitData() {
  return getTelegram()?.initData || "";
}

export function isInsideTelegram() {
  return Boolean(telegramInitData());
}

export function haptic(kind: "light" | "medium" | "heavy" = "light") {
  getTelegram()?.HapticFeedback?.impactOccurred(kind);
}
