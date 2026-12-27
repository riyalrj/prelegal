"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import type { SavedDocumentSummary } from "@/types/document";
import { useAuth } from "@/context/AuthContext";

interface SavedDocumentsDrawerProps {
  currentDocId: number | null;
  onClose: () => void;
  onSelect: (id: number) => void;
  onNew: () => void;
}

export function SavedDocumentsDrawer({
  currentDocId,
  onClose,
  onSelect,
  onNew,
}: SavedDocumentsDrawerProps) {
  const { expire } = useAuth();
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [docs, setDocs] = useState<SavedDocumentSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    dialog.showModal();
  }, []);

  const fetchDocs = useCallback(() => {
    setLoading(true);
    setError("");
    fetch("/api/saved-documents")
      .then((r) => {
        if (r.status === 401) {
          expire();
          return [];
        }
        if (!r.ok) throw new Error("Failed to load");
        return r.json();
      })
      .then((data) => setDocs(data))
      .catch(() => setError("Could not load documents"))
      .finally(() => setLoading(false));
  }, [expire]);

  useEffect(() => {
    fetchDocs();
  }, [fetchDocs]);

  function formatTimestamp(iso: string): string {
    const d = new Date(iso);
    return d.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      hour: "numeric",
      minute: "2-digit",
    });
  }

  return (
    <dialog
      ref={dialogRef}
      onClose={onClose}
      className="m-0 ml-auto h-dvh max-h-none w-80 max-w-full bg-white shadow-2xl backdrop:bg-foreground/40 p-0 rounded-l-xl"
    >
      <div className="flex flex-col h-full">
        <div className="px-4 py-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-foreground">
            My Documents
          </h2>
          <button
            onClick={() => dialogRef.current?.close()}
            className="text-muted hover:text-foreground transition-colors cursor-pointer p-1"
            aria-label="Close"
          >
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M5 5l10 10M15 5L5 15" />
            </svg>
          </button>
        </div>

        <div className="px-4 pb-4">
          <button
            onClick={() => {
              onNew();
              dialogRef.current?.close();
            }}
            className="w-full py-2.5 bg-primary text-white text-sm font-medium rounded-lg hover:opacity-90 transition-all cursor-pointer"
          >
            + New Document
          </button>
        </div>

        <div className="flex-1 min-h-0 overflow-y-auto px-4 pb-4">
          {loading && (
            <div className="space-y-3">
              {[1, 2, 3].map((i) => (
                <div key={i} className="bg-gray-50 rounded-lg p-4 animate-pulse">
                  <div className="h-4 bg-gray-200 rounded w-3/4 mb-2" />
                  <div className="h-3 bg-gray-200 rounded w-1/2" />
                </div>
              ))}
            </div>
          )}

          {error && (
            <div className="text-center py-8">
              <p className="text-sm text-red-600 mb-2">{error}</p>
              <button
                onClick={fetchDocs}
                className="text-sm text-primary hover:underline cursor-pointer"
              >
                Retry
              </button>
            </div>
          )}

          {!loading && !error && docs.length === 0 && (
            <div className="text-center py-8 text-muted">
              <p className="text-sm">No saved documents yet.</p>
              <p className="text-xs mt-1">
                Start a conversation and save your draft.
              </p>
            </div>
          )}

          {!loading && !error && docs.length > 0 && (
            <div className="space-y-2">
              {docs.map((doc) => (
                <button
                  key={doc.id}
                  onClick={() => {
                    onSelect(doc.id);
                    dialogRef.current?.close();
                  }}
                  className={`w-full text-left p-3 rounded-lg transition-all cursor-pointer ${
                    doc.id === currentDocId
                      ? "bg-primary/10 ring-1 ring-primary"
                      : "bg-gray-50 hover:bg-gray-100"
                  }`}
                >
                  <p className="text-sm font-medium text-foreground truncate">
                    {doc.title}
                  </p>
                  <p className="text-xs text-muted mt-0.5">
                    {formatTimestamp(doc.updatedAt)}
                  </p>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>
    </dialog>
  );
}
