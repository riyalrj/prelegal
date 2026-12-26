"use client";

import { useState, ReactNode } from "react";

interface User {
  id: number;
  name: string;
  email: string;
}

interface AuthGateProps {
  children: ReactNode;
}

export function AuthGate({ children }: AuthGateProps) {
  const [user, setUser] = useState<User | null>(null);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setPending(true);
    try {
      const resp = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: name.trim(), email: email.trim() }),
      });
      if (!resp.ok) {
        const data = await resp.json().catch(() => null);
        setError(data?.detail?.[0]?.msg || data?.detail || "Login failed");
        return;
      }
      setUser(await resp.json());
    } catch {
      setError("Could not connect to server");
    } finally {
      setPending(false);
    }
  }

  if (user) {
    return <>{children}</>;
  }

  return (
    <div className="flex-1 flex items-center justify-center bg-foreground px-4">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-accent tracking-tight">
            Prelegal
          </h1>
          <p className="mt-2 text-sm text-white/60">
            Draft legal agreements with AI
          </p>
        </div>
        <form
          onSubmit={handleSubmit}
          className="bg-white rounded-lg p-6 space-y-4"
        >
          <div>
            <label
              htmlFor="login-name"
              className="block text-sm font-medium text-foreground mb-1"
            >
              Name
            </label>
            <input
              id="login-name"
              type="text"
              required
              className="w-full px-3 py-2 border border-border rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-primary-light focus:border-transparent"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Your name"
            />
          </div>
          <div>
            <label
              htmlFor="login-email"
              className="block text-sm font-medium text-foreground mb-1"
            >
              Email
            </label>
            <input
              id="login-email"
              type="email"
              required
              className="w-full px-3 py-2 border border-border rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-primary-light focus:border-transparent"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@company.com"
            />
          </div>
          {error && (
            <p className="text-sm text-red-600">{error}</p>
          )}
          <button
            type="submit"
            disabled={pending}
            className="w-full py-2.5 bg-secondary text-white font-medium rounded-md hover:opacity-90 transition-colors disabled:opacity-50 cursor-pointer"
          >
            {pending ? "Signing in..." : "Sign In"}
          </button>
        </form>
      </div>
    </div>
  );
}
