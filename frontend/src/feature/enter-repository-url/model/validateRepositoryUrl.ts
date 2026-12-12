export function validateRepositoryUrl(value: string): string | null {
  try {
    const url = new URL(value.trim());
    if (url.protocol !== "https:" || url.hostname !== "github.com" || url.port || url.username || url.password || url.search || url.hash) return null;
    const path = url.pathname.replace(/\/$/, "").replace(/\.git$/, "");
    if (!/^\/[a-z\d](?:[a-z\d-]*[a-z\d])?\/[a-z\d_.-]+$/i.test(path)) return null;
    return `https://github.com${path}`;
  } catch {
    return null;
  }
}
