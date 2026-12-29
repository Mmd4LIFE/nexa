import { getToken } from "./api";

export type RealtimeEvent = {
  type?: string;
  notice_type?: string;
  title?: string;
  body?: string;
  payload?: string | null;
  href?: string | null;
  conversation_id?: string;
  session_id?: string;
  message?: {
    id?: string;
    body?: string;
    sender_id?: string;
    created_at?: string;
    client_id?: string | null;
  };
};

type Handler = (data: RealtimeEvent) => void;

const handlers = new Set<Handler>();
let socket: WebSocket | null = null;
let pingTimer = 0;
let retryTimer = 0;
let retries = 0;
let stopped = true;
let watching = false;

function wsUrl() {
  const token = getToken();
  const proto = window.location.protocol === "https:" ? "wss" : "ws";
  return `${proto}://${window.location.host}/ws?token=${encodeURIComponent(token || "")}`;
}

function clearTimers() {
  window.clearInterval(pingTimer);
  window.clearTimeout(retryTimer);
  pingTimer = 0;
  retryTimer = 0;
}

function scheduleOpen() {
  if (stopped || retryTimer) return;
  const wait = Math.min(8000, 500 * 2 ** Math.min(retries, 4));
  retries += 1;
  retryTimer = window.setTimeout(() => {
    retryTimer = 0;
    open();
  }, wait);
}

function open() {
  if (stopped) return;
  if (socket && (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING)) return;
  if (!getToken()) {
    scheduleOpen();
    return;
  }
  const ws = new WebSocket(wsUrl());
  socket = ws;
  ws.onopen = () => {
    retries = 0;
    if (ws.readyState === WebSocket.OPEN) ws.send("ping");
    pingTimer = window.setInterval(() => {
      if (ws.readyState === WebSocket.OPEN) ws.send("ping");
    }, 20000);
  };
  ws.onmessage = (ev) => {
    let data: RealtimeEvent;
    try {
      data = JSON.parse(String(ev.data));
    } catch {
      return;
    }
    handlers.forEach((handler) => {
      try {
        handler(data);
      } catch {
        /* ignore */
      }
    });
  };
  ws.onclose = () => {
    if (socket === ws) socket = null;
    clearTimers();
    if (!stopped && handlers.size) scheduleOpen();
  };
  ws.onerror = () => {
    try {
      ws.close();
    } catch {
      /* ignore */
    }
  };
}

function closeSock() {
  const ws = socket;
  socket = null;
  clearTimers();
  if (ws && ws.readyState < 2) ws.close();
}

function onVisible() {
  if (document.visibilityState !== "visible" || stopped || !handlers.size) return;
  if (!socket || socket.readyState !== WebSocket.OPEN) {
    closeSock();
    retries = 0;
    open();
    return;
  }
  try {
    socket.send("ping");
  } catch {
    closeSock();
    open();
  }
}

export function subscribeRealtime(handler: Handler) {
  stopped = false;
  handlers.add(handler);
  if (!watching) {
    watching = true;
    document.addEventListener("visibilitychange", onVisible);
  }
  open();
  return () => {
    handlers.delete(handler);
    if (handlers.size === 0) {
      stopped = true;
      closeSock();
    }
  };
}
