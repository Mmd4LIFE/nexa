import { AlignLeft, ArrowLeft, Grid3x3, Lock, MoreHorizontal, Plus, Settings } from "lucide-react";
import { useEffect, useMemo, useState, type ReactNode } from "react";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Avatar, Button } from "@/components/ui";
import { CreateShare } from "@/features/posts/CreateShare";
import { api } from "@/lib/api";
import { haptic } from "@/lib/telegram";
import { useStore } from "@/store";
import type { Post, Profile } from "@/types";
import { compactCount } from "./profilePath";

const INTENTION_LABEL: Record<string, string> = {
  DATING: "Dating",
  FRIENDSHIP: "Friendship",
  NETWORKING: "Networking",
  MEETING_NEW_PEOPLE: "Meeting people",
};

export function UserProfile({ userId, own }: { userId: string; own?: boolean }) {
  const me = useStore((s) => s.me);
  const navigate = useNavigate();
  const [profile, setProfile] = useState<Profile | null>(null);
  const [posts, setPosts] = useState<Post[]>([]);
  const [tab, setTab] = useState<"photo" | "text">("photo");
  const [error, setError] = useState<string | null>(null);
  const [menu, setMenu] = useState(false);
  const [compose, setCompose] = useState<"pick" | "photo" | "text" | null>(null);
  const [openPost, setOpenPost] = useState<Post | null>(null);
  const [busy, setBusy] = useState(false);

  const isOwn = Boolean(own || (me && userId === me.id) || profile?.relationship === "self");

  async function load() {
    setError(null);
    try {
      const data = await api.get<Profile>(isOwn ? "/api/v1/profiles/me" : `/api/v1/profiles/${userId}`);
      setProfile(data);
      if (!data.posts_locked) {
        const feed = await api.get<{ posts: Post[] }>(`/api/v1/posts/user/${data.id}`);
        setPosts(feed.posts);
      } else {
        setPosts([]);
      }
    } catch (e) {
      setProfile(null);
      setError(e instanceof Error ? e.message : "Profile is not available");
    }
  }

  useEffect(() => {
    load().catch(() => undefined);
  }, [userId, isOwn]);

  const photoPosts = useMemo(() => posts.filter((post) => post.kind !== "TEXT" && post.images.length > 0), [posts]);
  const textPosts = useMemo(() => posts.filter((post) => post.kind === "TEXT" || (!post.images.length && (post.body || post.caption))), [posts]);

  async function connect() {
    if (!profile) return;
    setBusy(true);
    try {
      await api.post("/api/v1/connections/requests", { user_id: profile.id });
      haptic("light");
      toast.success("Request sent");
      await load();
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not send request");
    } finally {
      setBusy(false);
    }
  }

  async function openChat() {
    if (!profile) return;
    setBusy(true);
    try {
      const conv = profile.conversation_id
        ? { id: profile.conversation_id }
        : await api.post<{ id: string }>("/api/v1/conversations/open", { user_id: profile.id });
      navigate(`/app/chats/${conv.id}`);
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not open chat");
    } finally {
      setBusy(false);
    }
  }

  if (error) {
    return (
      <div className="mx-auto flex min-h-dvh w-full max-w-lg flex-col px-4 pb-28 pt-6">
        {!isOwn && (
          <button onClick={() => navigate(-1)} className="mb-6 flex items-center gap-2 text-sm text-white/60">
            <ArrowLeft size={18} /> Back
          </button>
        )}
        <p className="text-white/50">{error}</p>
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="mx-auto min-h-dvh w-full max-w-lg px-4 pb-28 pt-10">
        <div className="h-24 w-24 animate-pulse rounded-full bg-ink-800" />
        <div className="mt-6 h-4 w-40 animate-pulse rounded bg-ink-800" />
        <div className="mt-3 h-3 w-56 animate-pulse rounded bg-ink-800" />
      </div>
    );
  }

  return (
    <div className="mx-auto min-h-dvh w-full max-w-lg pb-28">
      <header className="sticky top-0 z-20 flex items-center justify-between bg-ink-950/92 px-4 py-3 backdrop-blur">
        <div className="flex min-w-0 items-center gap-2">
          {!isOwn && (
            <button onClick={() => navigate(-1)} className="flex h-9 w-9 items-center justify-center text-white/70" aria-label="Back">
              <ArrowLeft size={20} />
            </button>
          )}
          <h1 className="truncate font-display text-2xl">{profile.public_name || "Profile"}</h1>
        </div>
        <div className="flex items-center gap-1">
          {isOwn && (
            <>
              <button onClick={() => setCompose("pick")} className="flex h-9 w-9 items-center justify-center text-white/70" aria-label="Share">
                <Plus size={20} />
              </button>
              <Link to="/app/profile/settings" className="flex h-9 w-9 items-center justify-center text-white/70" aria-label="Settings">
                <Settings size={20} />
              </Link>
            </>
          )}
          {!isOwn && (
            <button onClick={() => setMenu(true)} className="flex h-9 w-9 items-center justify-center text-white/70" aria-label="More">
              <MoreHorizontal size={20} />
            </button>
          )}
        </div>
      </header>

      <div className="px-4">
        <div className="flex items-center gap-6 pt-2">
          <Avatar src={profile.photo_url} name={profile.public_name} className="h-[86px] w-[86px] shrink-0 text-2xl ring-2 ring-bronze-500/40" />
          <div className="grid flex-1 grid-cols-3 text-center">
            <Stat label="Photos" value={profile.photo_count} />
            <Stat label="Texts" value={profile.text_count || 0} />
            {isOwn ? (
              <Link to="/app/network">
                <Stat label="Connections" value={profile.connection_count} />
              </Link>
            ) : (
              <Stat label="Connections" value={profile.connection_count} />
            )}
          </div>
        </div>

        <div className="mt-4">
          <p className="text-[15px] font-semibold">
            {profile.public_name}
            {profile.age ? <span className="font-normal text-white/55">, {profile.age}</span> : null}
          </p>
          {profile.headline && <p className="mt-0.5 text-sm text-white/70">{profile.headline}</p>}
          {(profile.occupation || profile.company) && (
            <p className="mt-0.5 text-sm text-white/45">
              {[profile.occupation, profile.company].filter(Boolean).join(" · ")}
            </p>
          )}
          {profile.city && <p className="mt-0.5 text-sm text-white/40">{profile.city}</p>}
          {profile.bio && <p className="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-white/75">{profile.bio}</p>}
          {profile.telegram?.username && (
            <p className="mt-1 text-sm text-bronze-400">@{profile.telegram.username}</p>
          )}
          {profile.visibility === "preview" && (
            <p className="mt-2 text-xs text-white/35">Connect to see the full profile, photos, and texts.</p>
          )}
        </div>

        {(profile.intentions.length > 0 || profile.interests.length > 0) && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {profile.intentions.map((item) => (
              <span key={item} className="rounded-full bg-bronze-500/15 px-2.5 py-1 text-[11px] text-bronze-400">
                {INTENTION_LABEL[item] || item}
              </span>
            ))}
            {profile.interests.map((item) => (
              <span key={item} className="rounded-full bg-white/10 px-2.5 py-1 text-[11px] text-white/60">
                {item}
              </span>
            ))}
          </div>
        )}

        {isOwn && profile.completion != null && profile.completion < 100 && (
          <Link to="/app/profile/edit" className="mt-4 block rounded-2xl bg-ink-900 px-3 py-2.5">
            <div className="flex items-center justify-between text-xs text-white/50">
              <span>Profile {profile.completion}% complete</span>
              <span className="text-bronze-400">Finish</span>
            </div>
            <div className="mt-2 h-1 overflow-hidden rounded-full bg-white/10">
              <div className="h-full rounded-full bg-bronze-500" style={{ width: `${profile.completion}%` }} />
            </div>
            {profile.completion_missing && profile.completion_missing.length > 0 && (
              <p className="mt-2 text-xs text-white/40">{profile.completion_missing.slice(0, 2).join(" · ")}</p>
            )}
          </Link>
        )}

        <div className="mt-4 flex gap-2">
          {isOwn && (
            <>
              <Button variant="ghost" className="flex-1 py-2.5" onClick={() => navigate("/app/profile/edit")}>
                Edit profile
              </Button>
              <Button variant="ghost" className="flex-1 py-2.5" onClick={() => navigate("/app/profile/settings")}>
                Anonymous link
              </Button>
            </>
          )}
          {!isOwn && profile.relationship === "connected" && (
            <Button className="flex-1 py-2.5" disabled={busy} onClick={() => void openChat()}>
              Message
            </Button>
          )}
          {!isOwn && profile.relationship === "none" && (
            <Button className="flex-1 py-2.5" disabled={busy} onClick={() => void connect()}>
              Connect
            </Button>
          )}
          {!isOwn && profile.relationship === "outgoing" && (
            <Button variant="ghost" className="flex-1 py-2.5" disabled>
              Requested
            </Button>
          )}
          {!isOwn && profile.relationship === "incoming" && profile.request_id && (
            <>
              <Button
                className="flex-1 py-2.5"
                disabled={busy}
                onClick={async () => {
                  await api.post(`/api/v1/connections/requests/${profile.request_id}/accept`);
                  toast.success("Connected");
                  load();
                }}
              >
                Accept
              </Button>
              <Button
                variant="ghost"
                className="flex-1 py-2.5"
                disabled={busy}
                onClick={async () => {
                  await api.post(`/api/v1/connections/requests/${profile.request_id}/reject`);
                  load();
                }}
              >
                Decline
              </Button>
            </>
          )}
        </div>
      </div>

      <div className="mt-5 flex border-y border-white/10">
        <TabButton active={tab === "photo"} onClick={() => setTab("photo")} icon={<Grid3x3 size={18} />} label="Photo" />
        <TabButton active={tab === "text"} onClick={() => setTab("text")} icon={<AlignLeft size={18} />} label="Text" />
      </div>

      {profile.posts_locked && (
        <div className="flex flex-col items-center px-8 py-16 text-center">
          <div className="flex h-14 w-14 items-center justify-center rounded-full border border-white/15">
            <Lock size={22} className="text-white/50" />
          </div>
          <p className="mt-4 font-medium">Private {tab === "photo" ? "photos" : "texts"}</p>
          <p className="mt-1 text-sm text-white/40">Connect with {profile.public_name} to see their {tab === "photo" ? "photos" : "texts"}.</p>
        </div>
      )}

      {tab === "photo" && !profile.posts_locked && photoPosts.length === 0 && (
        <div className="px-8 py-16 text-center text-sm text-white/40">
          {isOwn ? "Share a photo with your connections. No caption." : "No photos yet."}
          {isOwn && (
            <div className="mt-4">
              <Button className="px-4 py-2" onClick={() => setCompose("photo")}>
                Share photo
              </Button>
            </div>
          )}
        </div>
      )}

      {tab === "photo" && !profile.posts_locked && photoPosts.length > 0 && (
        <div className="grid grid-cols-3 gap-[2px]">
          {photoPosts.map((post) => {
            const img = post.images[0];
            return (
              <button key={post.id} className="relative aspect-square bg-ink-900" onClick={() => setOpenPost(post)}>
                <img src={img?.thumb_url || img?.url || ""} alt="" className="h-full w-full object-cover" />
              </button>
            );
          })}
        </div>
      )}

      {tab === "text" && !profile.posts_locked && textPosts.length === 0 && (
        <div className="px-8 py-16 text-center text-sm text-white/40">
          {isOwn ? "Write a short private note. No reactions." : "No texts yet."}
          {isOwn && (
            <div className="mt-4">
              <Button className="px-4 py-2" onClick={() => setCompose("text")}>
                Write text
              </Button>
            </div>
          )}
        </div>
      )}

      {tab === "text" && !profile.posts_locked && textPosts.length > 0 && (
        <div>
          {textPosts.map((post) => (
            <article key={post.id} className="border-b border-white/5 px-4 py-4">
              <p className="whitespace-pre-wrap text-[15px] leading-relaxed text-white/85">{post.body || post.caption}</p>
              <div className="mt-2 flex items-center justify-between text-[11px] text-white/30">
                <span>{new Date(post.created_at).toLocaleString()}</span>
                {isOwn && (
                  <button
                    className="text-red-300/80"
                    onClick={async () => {
                      if (!confirm("Delete this text?")) return;
                      await api.delete(`/api/v1/posts/${post.id}`);
                      load();
                    }}
                  >
                    Delete
                  </button>
                )}
              </div>
            </article>
          ))}
        </div>
      )}

      {compose && <CreateShare initial={compose} onClose={() => setCompose(null)} onCreated={() => load()} />}
      {openPost && (
        <PostSheet
          post={openPost}
          canDelete={isOwn}
          onClose={() => setOpenPost(null)}
          onDeleted={() => {
            setOpenPost(null);
            load();
          }}
        />
      )}
      {menu && profile && (
        <ProfileMenu
          profile={profile}
          onClose={() => setMenu(false)}
          onChanged={() => {
            setMenu(false);
            navigate(-1);
          }}
        />
      )}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div>
      <div className="text-lg font-semibold leading-none">{compactCount(value)}</div>
      <div className="mt-1 text-[11px] text-white/40">{label}</div>
    </div>
  );
}

function TabButton({
  active,
  onClick,
  icon,
  label,
}: {
  active: boolean;
  onClick: () => void;
  icon: ReactNode;
  label: string;
}) {
  return (
    <button
      onClick={onClick}
      className={`flex flex-1 items-center justify-center gap-2 py-3 text-xs uppercase tracking-[0.16em] ${
        active ? "border-b border-white text-white" : "text-white/35"
      }`}
    >
      {icon}
      {label}
    </button>
  );
}

function PostSheet({
  post,
  canDelete,
  onClose,
  onDeleted,
}: {
  post: Post;
  canDelete: boolean;
  onClose: () => void;
  onDeleted: () => void;
}) {
  return (
    <div className="fixed inset-0 z-40 bg-black/80" onClick={onClose}>
      <div className="mx-auto flex h-full w-full max-w-lg flex-col bg-ink-950" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between px-4 py-3">
          <button onClick={onClose} className="text-sm text-white/60">
            Close
          </button>
          {canDelete && (
            <button
              className="text-sm text-red-300"
              onClick={async () => {
                if (!confirm("Delete this post?")) return;
                await api.delete(`/api/v1/posts/${post.id}`);
                onDeleted();
              }}
            >
              Delete
            </button>
          )}
        </div>
        <div className="flex-1 overflow-y-auto">
          {post.images.map((img) => (
            <img key={img.id} src={img.url || img.thumb_url || ""} alt="" className="w-full object-cover" />
          ))}
          <p className="px-4 py-4 text-xs text-white/30">{new Date(post.created_at).toLocaleString()}</p>
        </div>
      </div>
    </div>
  );
}

function ProfileMenu({
  profile,
  onClose,
  onChanged,
}: {
  profile: Profile;
  onClose: () => void;
  onChanged: () => void;
}) {
  return (
    <div className="fixed inset-0 z-40 bg-black/60 p-4" onClick={onClose}>
      <div className="mx-auto mt-24 max-w-lg overflow-hidden rounded-3xl bg-ink-800" onClick={(e) => e.stopPropagation()}>
        {profile.relationship === "connected" && (
          <button
            className="block w-full px-5 py-4 text-left text-sm"
            onClick={async () => {
              if (!confirm("Remove this connection?")) return;
              await api.delete(`/api/v1/connections/${profile.id}`);
              toast.success("Connection removed");
              onChanged();
            }}
          >
            Remove connection
          </button>
        )}
        <button
          className="block w-full px-5 py-4 text-left text-sm"
          onClick={async () => {
            await api.post("/api/v1/safety/report", { target_type: "USER", target_id: profile.id, reason: "OTHER" });
            toast.success("Reported");
            onClose();
          }}
        >
          Report
        </button>
        <button
          className="block w-full px-5 py-4 text-left text-sm text-red-300"
          onClick={async () => {
            if (!confirm("Block this person?")) return;
            await api.post("/api/v1/safety/block", { user_id: profile.id });
            toast.success("Blocked");
            onChanged();
          }}
        >
          Block
        </button>
        <button className="block w-full border-t border-white/10 px-5 py-4 text-left text-sm text-white/50" onClick={onClose}>
          Cancel
        </button>
      </div>
    </div>
  );
}
