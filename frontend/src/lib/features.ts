import { useEffect, useState } from "react";
import { api } from "./api";

export type Features = { password_reset: boolean; safe_browsing: boolean };

/** Optional features the server has keys for. null until known; stays null if the request fails. */
export function useFeatures(): Features | null {
  const [f, setF] = useState<Features | null>(null);
  useEffect(() => {
    let live = true;
    api<Features>("/api/auth/features").then((r) => { if (live) setF(r); }).catch(() => { /* stay hidden */ });
    return () => { live = false; };
  }, []);
  return f;
}
