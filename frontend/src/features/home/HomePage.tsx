import { Plus } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { toast } from "sonner";
import { Button, Screen } from "@/components/ui";
import { api } from "@/lib/api";
import { MAX_CAPTION, MAX_IMAGES_PER_POST, MAX_UPLOAD_BYTES, prepareImage } from "@/lib/image";
import type { Post } from "@/types";

export function HomePage() {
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
          Your feed is quiet. Connect with people in Explore, then share a photo with them.
          <div className="mt-4">
            <Link to="/app/explore" className="text-bronze-400">
              Open Explore
            </Link>
          </div>
        </div>
      )}
      <div className="space-y-8">
        {posts.map((post) => (
          <article key={post.id} className="overflow-hidden rounded-3xl bg-ink-900">
            <div className="flex items-center gap-3 p-4">
              <img src={post.author.photo_url || ""} className="h-10 w-10 rounded-full object-cover" alt="" />
              <div>
                <div className="font-medium">{post.author.public_name}</div>
                <div className="text-xs text-white/40">{new Date(post.created_at).toLocaleString()}</div>
              </div>
            </div>
            <div className="flex snap-x overflow-x-auto">
              {post.images.map((img) => (
                <img key={img.id} src={img.url || img.thumb_url || ""} className="max-h-[70vh] w-full snap-center object-cover" alt="" />
              ))}
            </div>
            {post.caption && <p className="p-4 text-sm text-white/70">{post.caption}</p>}
          </article>
        ))}
      </div>
      {open && <CreatePost onClose={() => setOpen(false)} onCreated={load} />}
    </Screen>
  );
}

function CreatePost({ onClose, onCreated }: { onClose: () => void; onCreated: () => void }) {
  const [caption, setCaption] = useState("");
  const [files, setFiles] = useState<FileList | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit() {
    if (!files?.length) return toast.error("Choose at least one image");
    if (files.length > MAX_IMAGES_PER_POST) return toast.error(`Max ${MAX_IMAGES_PER_POST} images`);
    if (caption.length > MAX_CAPTION) return toast.error("Caption is too long");
    setBusy(true);
    const body = new FormData();
    if (caption.trim()) body.append("caption", caption.trim().slice(0, MAX_CAPTION));
    try {
      for (const file of Array.from(files)) {
        if (file.size > MAX_UPLOAD_BYTES) throw new Error("Each image must be under 5 MB");
        const blob = await prepareImage(file);
        body.append("files", blob, "photo.jpg");
      }
    } catch (e) {
      setBusy(false);
      return toast.error(e instanceof Error ? e.message : "Could not read image");
    }
    try {
      await api.post("/api/v1/posts/", body);
      onCreated();
      onClose();
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="fixed inset-0 z-40 bg-black/70 p-4">
      <div className="mx-auto max-w-lg rounded-3xl bg-ink-800 p-5">
        <h2 className="font-display text-2xl">Share privately</h2>
        <p className="mt-1 text-sm text-white/50">Only accepted connections can see this.</p>
        <input className="mt-4 block w-full text-sm" type="file" accept="image/jpeg,image/png,image/webp" multiple onChange={(e) => setFiles(e.target.files)} />
        <p className="mt-1 text-xs text-white/40">JPEG, PNG, or WebP · max 5 MB · resized to 1080px</p>
        <textarea
          className="mt-3 w-full rounded-2xl bg-ink-950 p-3 text-sm"
          placeholder="Optional caption"
          maxLength={MAX_CAPTION}
          value={caption}
          onChange={(e) => setCaption(e.target.value.slice(0, MAX_CAPTION))}
        />
        <div className="mt-4 flex gap-2">
          <Button variant="ghost" onClick={onClose}>
            Cancel
          </Button>
          <Button className="flex-1" disabled={busy} onClick={submit}>
            Publish
          </Button>
        </div>
      </div>
    </div>
  );
}
