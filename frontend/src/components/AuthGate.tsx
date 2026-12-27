"use client";

import { useState, type ReactNode } from "react";
import { useAuth } from "@/context/AuthContext";

interface AuthGateProps {
  children: ReactNode;
}

function AuthForm() {
  const { signUp, signIn } = useAuth();
  const [mode, setMode] = useState<"signin" | "signup">("signin");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setPending(true);
    try {
      let err: string | null;
      if (mode === "signup") {
        err = await signUp(name.trim(), email.trim(), password);
      } else {
        err = await signIn(email.trim(), password);
      }
      if (err) setError(err);
    } finally {
      setPending(false);
    }
  }

  function toggleMode() {
    setMode(mode === "signin" ? "signup" : "signin");
    setError("");
  }

  const inputClass =
    "w-full px-3 py-2.5 border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-light focus:border-transparent transition-shadow";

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
          className="bg-white rounded-xl shadow-lg p-6 space-y-4"
        >
          <h2 className="text-lg font-semibold text-foreground text-center">
            {mode === "signup" ? "Create Account" : "Sign In"}
          </h2>

          {mode === "signup" && (
            <div>
              <label
                htmlFor="auth-name"
                className="block text-sm font-medium text-foreground mb-1"
              >
                Name
              </label>
              <input
                id="auth-name"
                type="text"
                required
                autoComplete="name"
                className={inputClass}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Your name"
              />
            </div>
          )}
          <div>
            <label
              htmlFor="auth-email"
              className="block text-sm font-medium text-foreground mb-1"
            >
              Email
            </label>
            <input
              id="auth-email"
              type="email"
              required
              autoComplete="email"
              className={inputClass}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@company.com"
            />
          </div>
          <div>
            <label
              htmlFor="auth-password"
              className="block text-sm font-medium text-foreground mb-1"
            >
              Password
            </label>
            <input
              id="auth-password"
              type="password"
              required
              autoComplete={mode === "signup" ? "new-password" : "current-password"}
              minLength={mode === "signup" ? 8 : undefined}
              maxLength={128}
              className={inputClass}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={mode === "signup" ? "At least 8 characters" : "Your password"}
            />
          </div>
          {error && (
            <p className="text-sm text-red-600 bg-red-50 px-3 py-2 rounded-lg">
              {error}
            </p>
          )}
          <button
            type="submit"
            disabled={pending}
            className="w-full py-2.5 bg-secondary text-white font-medium rounded-lg hover:opacity-90 transition-all disabled:opacity-50 cursor-pointer"
          >
            {pending
              ? mode === "signup"
                ? "Creating account..."
                : "Signing in..."
              : mode === "signup"
                ? "Create Account"
                : "Sign In"}
          </button>
          <p className="text-center text-sm text-muted">
            {mode === "signin" ? (
              <>
                No account?{" "}
                <button
                  type="button"
                  onClick={toggleMode}
                  className="text-primary font-medium hover:underline cursor-pointer"
                >
                  Sign up
                </button>
              </>
            ) : (
              <>
                Already have an account?{" "}
                <button
                  type="button"
                  onClick={toggleMode}
                  className="text-primary font-medium hover:underline cursor-pointer"
                >
                  Sign in
                </button>
              </>
            )}
          </p>
          <p className="text-center text-xs text-muted">
            Accounts reset when the server restarts.
          </p>
        </form>
      </div>
    </div>
  );
}

export function AuthGate({ children }: AuthGateProps) {
  const { status } = useAuth();

  if (status === "loading") {
    return (
      <div className="flex-1 flex items-center justify-center bg-foreground">
        <div className="w-8 h-8 border-4 border-white/20 border-t-white rounded-full animate-spin" />
      </div>
    );
  }

  if (status === "anonymous") {
    return <AuthForm />;
  }

  return <>{children}</>;
}
