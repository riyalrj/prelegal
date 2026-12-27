"use client";

import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  type ReactNode,
} from "react";
import type { User } from "@/types/document";

type AuthStatus = "loading" | "anonymous" | "authenticated";

interface AuthContextValue {
  user: User | null;
  status: AuthStatus;
  signUp: (name: string, email: string, password: string) => Promise<string | null>;
  signIn: (email: string, password: string) => Promise<string | null>;
  signOut: () => Promise<void>;
  expire: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

function extractError(data: unknown, fallback: string): string {
  if (!data || typeof data !== "object") return fallback;
  const d = data as Record<string, unknown>;
  if (typeof d.detail === "string") return d.detail;
  if (Array.isArray(d.detail) && d.detail.length > 0) {
    const first = d.detail[0];
    if (typeof first === "object" && first && "msg" in first) {
      return String((first as Record<string, unknown>).msg);
    }
  }
  return fallback;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [status, setStatus] = useState<AuthStatus>("loading");

  useEffect(() => {
    fetch("/api/auth/me")
      .then((r) => {
        if (r.ok) return r.json();
        return null;
      })
      .then((data) => {
        if (data) {
          setUser(data);
          setStatus("authenticated");
        } else {
          setStatus("anonymous");
        }
      })
      .catch(() => setStatus("anonymous"));
  }, []);

  const signUp = useCallback(
    async (name: string, email: string, password: string): Promise<string | null> => {
      try {
        const resp = await fetch("/api/auth/signup", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name, email, password }),
        });
        if (!resp.ok) {
          const data = await resp.json().catch(() => null);
          return extractError(data, "Sign up failed");
        }
        const userData = await resp.json();
        setUser(userData);
        setStatus("authenticated");
        return null;
      } catch {
        return "Could not connect to server";
      }
    },
    [],
  );

  const signIn = useCallback(
    async (email: string, password: string): Promise<string | null> => {
      try {
        const resp = await fetch("/api/auth/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email, password }),
        });
        if (!resp.ok) {
          const data = await resp.json().catch(() => null);
          return extractError(data, "Invalid email or password");
        }
        const userData = await resp.json();
        setUser(userData);
        setStatus("authenticated");
        return null;
      } catch {
        return "Could not connect to server";
      }
    },
    [],
  );

  const signOut = useCallback(async () => {
    await fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
    setUser(null);
    setStatus("anonymous");
  }, []);

  const expire = useCallback(() => {
    setUser(null);
    setStatus("anonymous");
  }, []);

  return (
    <AuthContext.Provider value={{ user, status, signUp, signIn, signOut, expire }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
