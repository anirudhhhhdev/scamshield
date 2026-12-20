import { useSyncExternalStore } from "react";
import { serverStatus } from "../lib/api";

/** Shown while any request has taken longer than 3 s - usually the free server waking up (A3). */
export default function WakeBanner() {
  const waking = useSyncExternalStore(serverStatus.subscribe, serverStatus.isWaking, () => false);
  if (!waking) return null;
  return (
    <div className="wake-banner" role="status" data-testid="wake-banner">
      <span className="spinner" aria-hidden />
      Waking up the free server, this can take up to a minute…
    </div>
  );
}
