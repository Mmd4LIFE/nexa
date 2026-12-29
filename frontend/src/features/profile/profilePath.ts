export function profilePath(userId: string, meId?: string | null) {
  if (meId && userId === meId) return "/app/profile";
  return `/app/u/${userId}`;
}

export function compactCount(n: number) {
  if (n < 1000) return String(n);
  if (n < 10000) return `${(n / 1000).toFixed(1).replace(/\.0$/, "")}k`;
  if (n < 1_000_000) return `${Math.round(n / 1000)}k`;
  return `${(n / 1_000_000).toFixed(1).replace(/\.0$/, "")}m`;
}
