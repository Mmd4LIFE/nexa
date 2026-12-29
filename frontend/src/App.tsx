import { Compass, Home, MessageCircle, UserRound, Users } from "lucide-react";
import { useEffect } from "react";
import { NavLink, Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { api, getToken, setToken } from "./lib/api";
import { consumeDeepLink, isInsideTelegram, peekDeepLink, rememberPath, telegramInitData } from "./lib/telegram";
import { useStore } from "./store";
import type { Me } from "./types";
import { AdminPage } from "./features/admin/AdminPage";
import { AnonymousLanding } from "./features/anonymous/AnonymousLanding";
import { ChatsPage } from "./features/messaging/ChatsPage";
import { ConversationPage } from "./features/messaging/ConversationPage";
import { AnonymousThread } from "./features/anonymous/AnonymousThread";
import { ExplorePage } from "./features/discovery/ExplorePage";
import { HomePage } from "./features/home/HomePage";
import { NetworkPage } from "./features/network/NetworkPage";
import { OnboardingPage } from "./features/onboarding/OnboardingPage";
import { EditProfilePage } from "./features/profile/EditProfilePage";
import { ProfilePage } from "./features/profile/ProfilePage";
import { SettingsPage } from "./features/profile/SettingsPage";
import { UserPage } from "./features/profile/UserPage";
import { WelcomePage } from "./features/auth/WelcomePage";
import { MarketingPage } from "./features/marketing/MarketingPage";
import { InAppNotice } from "./features/notifications/InAppNotice";
import { cn } from "./lib/cn";

export default function App() {
  const { me, setMe, booting, setBooting } = useStore();
  const location = useLocation();
  const navigate = useNavigate();
  const publicPage = location.pathname.startsWith("/a/");

  useEffect(() => {
    if (publicPage || !isInsideTelegram()) {
      setBooting(false);
      return;
    }
    async function boot() {
      try {
        if (!getToken()) {
          const res = await api.post<{ token: string; user: Me }>("/api/v1/auth/telegram", {
            init_data: telegramInitData(),
          });
          setToken(res.token);
          setMe(res.user);
        } else {
          const me = await api.get<Me>("/api/v1/auth/me");
          setMe(me);
        }
      } catch {
        /* stay logged out */
      } finally {
        setBooting(false);
      }
    }
    boot();
  }, [setMe, setBooting, publicPage]);

  useEffect(() => {
    if (booting) return;
    const dest = peekDeepLink();
    if (!dest) return;
    if (dest === location.pathname || dest === `${location.pathname}${location.search}`) {
      consumeDeepLink();
      return;
    }
    if (dest.startsWith("/a/") || me?.onboarding_completed) {
      navigate(dest, { replace: true });
    }
  }, [booting, me, location.pathname, location.search, navigate]);

  if (booting && !publicPage) {
    return (
      <div className="flex min-h-dvh items-center justify-center">
        <div className="text-center">
          <p className="font-display text-4xl text-bronze-400">Nexa</p>
          <p className="mt-2 text-sm text-white/50">Opening a quieter kind of social</p>
        </div>
      </div>
    );
  }

  const inThread = /^\/app\/(chats|anonymous)\/[^/]+/.test(location.pathname);
  const inProfileForm = /^\/app\/profile\/(edit|settings)$/.test(location.pathname);
  const showNav = Boolean(me?.onboarding_completed && location.pathname.startsWith("/app") && !inThread && !inProfileForm);

  return (
    <div className="min-h-dvh bg-ink-950">
      {me?.onboarding_completed && <InAppNotice />}
      <Routes>
        <Route path="/" element={<RootGate />} />
        <Route
          path="/onboarding"
          element={
            !isInsideTelegram() ? (
              <Navigate to="/" replace />
            ) : !me ? (
              <Navigate to="/" />
            ) : me.onboarding_completed ? (
              <Navigate to="/app/home" replace />
            ) : (
              <OnboardingPage />
            )
          }
        />
        <Route path="/app/home" element={<Guard><HomePage /></Guard>} />
        <Route path="/app/explore" element={<Guard><ExplorePage /></Guard>} />
        <Route path="/app/network" element={<Guard><NetworkPage /></Guard>} />
        <Route path="/app/chats" element={<Guard><ChatsPage /></Guard>} />
        <Route path="/app/chats/:id" element={<Guard><ConversationPage /></Guard>} />
        <Route path="/app/anonymous/:id" element={<Guard><AnonymousThread /></Guard>} />
        <Route path="/app/profile" element={<Guard><ProfilePage /></Guard>} />
        <Route path="/app/profile/edit" element={<Guard><EditProfilePage /></Guard>} />
        <Route path="/app/profile/settings" element={<Guard><SettingsPage /></Guard>} />
        <Route path="/app/u/:id" element={<Guard><UserPage /></Guard>} />
        <Route path="/a/:token" element={<AnonymousLanding />} />
        <Route path="/admin" element={<AdminPage />} />
      </Routes>
      {showNav && <BottomNav />}
    </div>
  );
}

function RootGate() {
  const me = useStore((s) => s.me);
  const dest = peekDeepLink();
  if (dest && (me?.onboarding_completed || dest.startsWith("/a/"))) {
    return <Navigate to={dest} replace />;
  }
  if (me?.onboarding_completed) return <Navigate to="/app/home" replace />;
  if (me) return <Navigate to="/onboarding" replace />;
  if (!isInsideTelegram()) return <MarketingPage />;
  return <WelcomePage />;
}

function Guard({ children }: { children: React.ReactNode }) {
  const me = useStore((s) => s.me);
  const location = useLocation();
  if (!isInsideTelegram()) return <Navigate to="/" replace />;
  if (!me) {
    rememberPath(location.pathname, location.search);
    return <Navigate to="/" />;
  }
  if (!me.onboarding_completed) return <Navigate to="/onboarding" />;
  return <>{children}</>;
}

function BottomNav() {
  const unread = useStore((s) => s.unread);
  const items = [
    { to: "/app/home", label: "Home", icon: Home },
    { to: "/app/explore", label: "Explore", icon: Compass },
    { to: "/app/network", label: "Network", icon: Users },
    { to: "/app/chats", label: "Chats", icon: MessageCircle, badge: unread },
    { to: "/app/profile", label: "Profile", icon: UserRound },
  ];
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-30 border-t border-white/10 bg-ink-950/95 backdrop-blur">
      <div className="mx-auto flex max-w-lg items-center justify-around px-2 pb-[max(0.5rem,var(--tg-safe-bottom))] pt-2">
        {items.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              cn("flex flex-col items-center gap-1 px-3 py-1 text-[11px]", isActive ? "text-bronze-400" : "text-white/40")
            }
          >
            <span className="relative">
              <item.icon size={20} />
              {item.badge ? (
                <span className="absolute -right-2 -top-1 min-w-4 rounded-full bg-bronze-500 px-1 text-center text-[9px] font-medium leading-4 text-ink-950">
                  {item.badge > 9 ? "9+" : item.badge}
                </span>
              ) : null}
            </span>
            {item.label}
          </NavLink>
        ))}
      </div>
    </nav>
  );
}
