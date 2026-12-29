export const MAX_UPLOAD_BYTES = 5 * 1024 * 1024;
export const MAX_IMAGE_EDGE = 1080;
export const MAX_IMAGES_PER_POST = 1;
export const MAX_TEXT_POST = 280;

function loadImage(file: File): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      URL.revokeObjectURL(url);
      resolve(img);
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error("Could not read that image"));
    };
    img.src = url;
  });
}

export async function prepareImage(file: File): Promise<Blob> {
  if (!file.type.startsWith("image/")) {
    throw new Error("Choose a JPEG, PNG, or WebP image");
  }
  if (file.size > MAX_UPLOAD_BYTES) {
    throw new Error("Image must be under 5 MB");
  }
  const img = await loadImage(file);
  const scale = Math.min(MAX_IMAGE_EDGE / img.width, MAX_IMAGE_EDGE / img.height, 1);
  const width = Math.max(1, Math.round(img.width * scale));
  const height = Math.max(1, Math.round(img.height * scale));
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("Could not process image");
  ctx.drawImage(img, 0, 0, width, height);
  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.82));
  if (!blob) throw new Error("Could not process image");
  if (blob.size > MAX_UPLOAD_BYTES) {
    throw new Error("Image is still too large after resize");
  }
  return blob;
}
