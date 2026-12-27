"use client";

import { useState, useRef, useEffect, type Dispatch, type SetStateAction } from "react";
import type { ChatMessage, ChatResponse, Values } from "@/types/document";
import { localToday } from "@/lib/document";

interface DocumentChatProps {
  documentType: string | null;
  values: Values;
  messages: ChatMessage[];
  setMessages: Dispatch<SetStateAction<ChatMessage[]>>;
  onUpdate: (response: ChatResponse) => void;
}

export const GREETING: ChatMessage = {
  role: "assistant",
  content:
    "Hi! I can help you draft a legal agreement. What kind of document do you need? For example, an NDA, a cloud service agreement, a partnership agreement, or something else?",
};

export function DocumentChat({
  documentType,
  values,
  messages,
  setMessages,
  onUpdate,
}: DocumentChatProps) {
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const listRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const lastRequestRef = useRef<ChatMessage[]>([]);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight;
    }
  }, [messages, pending]);

  useEffect(() => {
    if (!pending) {
      inputRef.current?.focus();
    }
  }, [pending]);

  useEffect(() => {
    return () => {
      abortRef.current?.abort();
    };
  }, []);

  async function request(history: ChatMessage[]) {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    setPending(true);
    setError("");
    try {
      const resp = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          messages: history.slice(-30),
          documentType,
          values,
          today: localToday(),
        }),
        signal: controller.signal,
      });
      if (controller.signal.aborted) return;
      if (!resp.ok) {
        const body = await resp.json().catch(() => null);
        const detail = body?.detail;
        setError(
          typeof detail === "string"
            ? detail
            : "Something went wrong. Please try again.",
        );
        return;
      }
      const result: ChatResponse = await resp.json();
      if (controller.signal.aborted) return;
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: result.reply },
      ]);
      onUpdate(result);
    } catch (e) {
      if (e instanceof DOMException && e.name === "AbortError") return;
      setError("Could not connect to server");
    } finally {
      setPending(false);
    }
  }

  function send() {
    const text = input.trim();
    if (!text || pending) return;
    const userMsg: ChatMessage = { role: "user", content: text };
    const history = [...messages, userMsg];
    setMessages(history);
    setInput("");
    lastRequestRef.current = history;
    inputRef.current?.focus();
    request(history);
  }

  function retry() {
    if (pending || lastRequestRef.current.length === 0) return;
    request(lastRequestRef.current);
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      send();
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div
        ref={listRef}
        className="flex-1 min-h-0 overflow-y-auto p-4 space-y-3"
        aria-live="polite"
      >
        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[85%] px-4 py-2.5 rounded-2xl text-sm whitespace-pre-wrap ${
                msg.role === "user"
                  ? "bg-primary text-white rounded-br-md"
                  : "bg-gray-100 text-foreground rounded-bl-md"
              }`}
            >
              {msg.content}
            </div>
          </div>
        ))}
        {pending && (
          <div className="flex justify-start">
            <div className="bg-gray-100 text-muted px-4 py-2.5 rounded-2xl rounded-bl-md text-sm flex items-center gap-1">
              <span className="w-1.5 h-1.5 bg-muted rounded-full animate-pulse" />
              <span className="w-1.5 h-1.5 bg-muted rounded-full animate-pulse [animation-delay:0.2s]" />
              <span className="w-1.5 h-1.5 bg-muted rounded-full animate-pulse [animation-delay:0.4s]" />
              <span className="sr-only">Thinking</span>
            </div>
          </div>
        )}
      </div>

      {error && (
        <div className="mx-4 mb-2 flex items-center justify-between gap-2 px-3 py-2 bg-red-50 text-red-700 text-sm rounded-lg">
          <span>{error}</span>
          <button
            onClick={retry}
            className="shrink-0 px-3 py-1 text-xs font-medium bg-red-100 hover:bg-red-200 rounded-md transition-colors cursor-pointer"
          >
            Retry
          </button>
        </div>
      )}

      <div className="p-4 pt-2">
        <div className="flex gap-2 items-end">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            maxLength={4000}
            rows={1}
            placeholder="Type your message..."
            aria-label="Chat message"
            className="flex-1 px-3 py-2.5 border border-border rounded-lg text-sm resize-none focus:outline-none focus:ring-2 focus:ring-primary-light focus:border-transparent transition-shadow"
            style={{ minHeight: "42px", maxHeight: "120px" }}
          />
          <button
            onClick={send}
            disabled={pending || !input.trim()}
            className="px-4 py-2.5 bg-secondary text-white text-sm font-medium rounded-lg hover:opacity-90 transition-all disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
