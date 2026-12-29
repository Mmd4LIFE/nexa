import { ImagePlus, Type } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui";
import { api } from "@/lib/api";
import { MAX_TEXT_POST, MAX_UPLOAD_BYTES, prepareImage } from "@/lib/image";

type Mode = "pick" | "photo" | "text";

export function CreateShare({
  onClose,
  onCreated,
  initial = "pick",
}: {
  onClose: () => void;
  onCreated: () => void;
  initial?: Mode;
}) {
  const [mode, setMode] = useState<Mode>(initial);
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [body, setBody] = useState("");
  const [busy, setBusy] = useState(false);

  async function publishPhoto() {
    if (!file) return toast.error("Choose a photo");
    setBusy(true);
    try {
      if (file.size > MAX_UPLOAD_BYTES) throw new Error("Image must be under 5 MB");
      const blob = await prepareImage(file);
      const form = new FormData();
      form.append("file", blob, "photo.jpg");
      await api.post("/api/v1/posts/", form);
      onCreated();
      onClose();
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  async function publishText() {
    const text = body.trim();
    if (!text) return toast.error("Write something first");
    if (text.length > MAX_TEXT_POST) return toast.error(`Max ${MAX_TEXT_POST} characters`);
    setBusy(true);
    try {
      await api.post("/api/v1/posts/text", { body: text });
      onCreated();
      onClose();
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not publish");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="fixed inset-0 z-40 bg-black/70 p-4">
      <div className="mx-auto max-w-lg rounded-3xl bg-ink-800 p-5">
        {mode === "pick" && (
          <>
            <h2 className="font-display text-2xl">Share privately</h2>
            <p className="mt-1 text-sm text-white/50">Only accepted connections can see this.</p>
            <div className="mt-5 grid grid-cols-2 gap-3">
              <button
                onClick={() => setMode("photo")}
                className="rounded-3xl border border-white/10 bg-ink-900 p-4 text-left"
              >
                <ImagePlus className="text-bronze-400" size={22} />
                <div className="mt-3 font-medium">Photo</div>
                <div className="mt-1 text-xs text-white/40">Image only, no caption</div>
              </button>
              <button
                onClick={() => setMode("text")}
                className="rounded-3xl border border-white/10 bg-ink-900 p-4 text-left"
              >
                <Type className="text-bronze-400" size={22} />
                <div className="mt-3 font-medium">Text</div>
                <div className="mt-1 text-xs text-white/40">A short note, like X</div>
              </button>
            </div>
            <Button variant="ghost" className="mt-4 w-full" onClick={onClose}>
              Cancel
            </Button>
          </>
        )}

        {mode === "photo" && (
          <>
            <h2 className="font-display text-2xl">Photo</h2>
            <p className="mt-1 text-sm text-white/50">One image. No caption.</p>
            <label className="mt-4 flex min-h-48 cursor-pointer items-center justify-center overflow-hidden rounded-3xl border border-dashed border-white/15 bg-ink-950">
              {preview ? (
                <img src={preview} alt="" className="max-h-72 w-full object-cover" />
              ) : (
                <span className="text-sm text-white/40">Choose a photo</span>
              )}
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                className="hidden"
                onChange={(e) => {
                  const next = e.target.files?.[0] || null;
                  setFile(next);
                  setPreview(next ? URL.createObjectURL(next) : null);
                }}
              />
            </label>
            <p className="mt-2 text-xs text-white/40">JPEG, PNG, or WebP · max 5 MB</p>
            <div className="mt-4 flex gap-2">
              <Button variant="ghost" onClick={() => (initial === "photo" ? onClose() : setMode("pick"))}>
                Back
              </Button>
              <Button className="flex-1" disabled={busy} onClick={() => void publishPhoto()}>
                Share photo
              </Button>
            </div>
          </>
        )}

        {mode === "text" && (
          <>
            <h2 className="font-display text-2xl">Text</h2>
            <p className="mt-1 text-sm text-white/50">A short private note. No reactions.</p>
            <textarea
              className="mt-4 min-h-32 w-full rounded-2xl bg-ink-950 p-3 text-sm"
              placeholder="What's on your mind?"
              maxLength={MAX_TEXT_POST}
              value={body}
              onChange={(e) => setBody(e.target.value.slice(0, MAX_TEXT_POST))}
            />
            <p className="mt-1 text-right text-xs text-white/35">
              {body.trim().length}/{MAX_TEXT_POST}
            </p>
            <div className="mt-4 flex gap-2">
              <Button variant="ghost" onClick={() => (initial === "text" ? onClose() : setMode("pick"))}>
                Back
              </Button>
              <Button className="flex-1" disabled={busy} onClick={() => void publishText()}>
                Share text
              </Button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
