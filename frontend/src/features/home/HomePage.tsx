import { Plus } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { toast } from "sonner";
import { Button, Screen } from "@/components/ui";
import { CreateShare } from "@/features/posts/CreateShare";
import { profilePath } from "@/features/profile/profilePath";
import { api } from "@/lib/api";
import { useStore } from "@/store";
import type { Post } from "@/types";

export function HomePage() {
  const me = useStore((s) => s.me);
  const [posts, setPosts] = useState<Post[]>([]);
  const [open, setOpen] = useState(false);

  async function load() {
    const data = await api.get<{ posts: Post[] }>("/api/v1/posts/feed");
    setPosts(data.posts);
  }

  useEffect(() => {
    load().catch(() => toast.error("Could not load feed"));
  }, []);

  return (
    <Screen>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-bronze-400">Home</p>
          <h1 className="font-display text-3xl">Private moments</h1>
        </div>
        <Button onClick={() => setOpen(true)} className="px-3 py-2">
          <Plus size={18} />
        </Button>
      </div>
      {posts.length === 0 && (
        <div className="rounded-3xl border border-white/10 bg-ink-900 p-6 text-white/60">
          Your feed is quiet. Connect with people in Explore, then share a photo or a short text.
          <div className="mt-4">
            <Link to="/app/explore" className="text-bronze-400">
              Open Explore
            </Link>
          </div>
        </div>
      )}
      <div className="space-y-5">
        {posts.map((post) => (
          <article key={post.id} className="overflow-hidden rounded-3xl bg-ink-900">
            <Link to={profilePath(post.author.id, me?.id)} className="flex items-center gap-3 p-4">
              <img src={post.author.photo_url || ""} className="h-10 w-10 rounded-full object-cover bg-ink-800" alt="" />
              <div>
                <div className="font-medium">{post.author.public_name}</div>
                <div className="text-xs text-white/40">{new Date(post.created_at).toLocaleString()}</div>
              </div>
            </Link>
            {post.kind === "TEXT" || (!post.images.length && (post.body || post.caption)) ? (
              <p className="whitespace-pre-wrap px-4 pb-4 text-[15px] leading-relaxed text-white/85">
                {post.body || post.caption}
              </p>
            ) : (
              post.images[0] && (
                <img
                  src={post.images[0].url || post.images[0].thumb_url || ""}
                  className="max-h-[70vh] w-full object-cover"
                  alt=""
                />
              )
            )}
          </article>
        ))}
      </div>
      {open && <CreateShare onClose={() => setOpen(false)} onCreated={load} />}
    </Screen>
  );
}
