"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { ApiError, getMe, type User } from "./api";

const KEY = "xorshield.token";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(KEY);
}

function setToken(token: string | null): void {
  if (token) window.localStorage.setItem(KEY, token);
  else window.localStorage.removeItem(KEY);
}

interface AuthState {
  token: string | null;
  user: User | null;
  loading: boolean;
  signIn: (token: string) => Promise<void>;
  signOut: () => void;
  refresh: () => Promise<void>;
}

const AuthContext = createContext<AuthState>({
  token: null,
  user: null,
  loading: true,
  signIn: async () => {},
  signOut: () => {},
  refresh: async () => {},
});

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setTokenState] = useState<string | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const saved = getToken();
    if (!saved) {
      setLoading(false);
      return;
    }
    getMe(saved)
      .then((u) => {
        setTokenState(saved);
        setUser(u);
      })
      .catch((e: unknown) => {
        // Only a 401 means the token itself is bad. Anything else (sleeping
        // backend, network blip) must NOT destroy the session — keep the
        // token so a refresh or retry recovers instead of logging out.
        if (e instanceof ApiError && e.status === 401) {
          setToken(null);
        } else {
          setTokenState(saved);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  const signIn = useCallback(async (next: string) => {
    const u = await getMe(next);
    setToken(next);
    setTokenState(next);
    setUser(u);
  }, []);

  const signOut = useCallback(() => {
    setToken(null);
    setTokenState(null);
    setUser(null);
  }, []);

  const refresh = useCallback(async () => {
    const saved = getToken();
    if (!saved) return;
    try {
      const u = await getMe(saved);
      setTokenState(saved);
      setUser(u);
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) {
        setToken(null);
        setTokenState(null);
        setUser(null);
      }
      // Otherwise the backend is unreachable: leave the session untouched.
    }
  }, []);

  return (
    <AuthContext.Provider value={{ token, user, loading, signIn, signOut, refresh }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthState {
  return useContext(AuthContext);
}
