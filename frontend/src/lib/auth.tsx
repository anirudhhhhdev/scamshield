import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { api, tokenStore } from "./api";

export type User = { id: string; name: string; email: string; is_demo?: boolean };
type AuthResp = { token: string; user: User; demo_refreshing?: boolean };

type AuthCtx = {
  user: User | null;
  loading: boolean;
  /** true right after a demo sign-in while the server re-seeds stale demo data in the background */
  demoRefreshing: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  demo: () => Promise<void>;
  changePassword: (current: string, next: string) => Promise<void>;
  logoutAll: () => Promise<void>;
  deleteAccount: (password: string, confirm: string) => Promise<void>;
  logout: () => void;
};

const Ctx = createContext<AuthCtx | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  // only "loading" when there is a stored token to check - decided once, not inside the effect
  const [loading, setLoading] = useState(() => Boolean(tokenStore.get()));
  const [demoRefreshing, setDemoRefreshing] = useState(false);

  useEffect(() => {
    if (!tokenStore.get()) return;
    api<User>("/api/auth/me").then(setUser).catch(() => tokenStore.set(null)).finally(() => setLoading(false));
  }, []);

  const finish = (r: AuthResp) => {
    tokenStore.set(r.token);
    setUser(r.user);
    setDemoRefreshing(Boolean(r.demo_refreshing));
  };
  const login = useCallback(async (email: string, password: string) => {
    finish(await api<AuthResp>("/api/auth/login", { method: "POST", json: { email, password } }));
  }, []);
  const register = useCallback(async (name: string, email: string, password: string) => {
    finish(await api<AuthResp>("/api/auth/register", { method: "POST", json: { name, email, password } }));
  }, []);
  const demo = useCallback(async () => {
    finish(await api<AuthResp>("/api/auth/demo", { method: "POST" }));
  }, []);
  const logout = useCallback(() => { tokenStore.set(null); setUser(null); }, []);
  const changePassword = useCallback(async (current_password: string, new_password: string) => {
    finish(await api<AuthResp>("/api/auth/change-password", { method: "POST", json: { current_password, new_password } }));
  }, []);
  const logoutAll = useCallback(async () => {
    await api("/api/auth/logout-all", { method: "POST" });
    logout();
  }, [logout]);
  const deleteAccount = useCallback(async (password: string, confirm: string) => {
    await api("/api/auth/me", { method: "DELETE", json: { password, confirm } });
    logout();
  }, [logout]);

  return (
    <Ctx.Provider value={{ user, loading, demoRefreshing, login, register, demo, changePassword, logoutAll, deleteAccount, logout }}>
      {children}
    </Ctx.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const c = useContext(Ctx);
  if (!c) throw new Error("useAuth outside AuthProvider");
  return c;
}
