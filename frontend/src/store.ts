import { create } from "zustand";
import type { Me } from "./types";

type Store = {
  me: Me | null;
  setMe: (me: Me | null) => void;
  booting: boolean;
  setBooting: (v: boolean) => void;
  unread: number;
  setUnread: (n: number) => void;
};

export const useStore = create<Store>((set) => ({
  me: null,
  setMe: (me) => set({ me }),
  booting: true,
  setBooting: (booting) => set({ booting }),
  unread: 0,
  setUnread: (unread) => set({ unread }),
}));
