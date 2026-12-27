"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import type {
  DocumentDef,
  Values,
  ChatMessage,
  ChatResponse,
} from "@/types/document";
import { useAuth } from "@/context/AuthContext";
import { DocumentChat, GREETING } from "@/components/DocumentChat";
import { DocumentPreview } from "@/components/DocumentPreview";
import { SavedDocumentsDrawer } from "@/components/SavedDocumentsDrawer";
import { mergeValues } from "@/lib/document";

export default function Home() {
  const { user, signOut, expire } = useAuth();

  const [documents, setDocuments] = useState<DocumentDef[]>([]);
  const [docsLoading, setDocsLoading] = useState(true);
  const [documentType, setDocumentType] = useState<string | null>(null);
  const [values, setValues] = useState<Values>({});
  const [missing, setMissing] = useState<string[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([GREETING]);
  const [sessionKey, setSessionKey] = useState(0);

  const [savedId, setSavedId] = useState<number | null>(null);
  const [dirty, setDirty] = useState(false);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const [drawerOpen, setDrawerOpen] = useState(false);
  const generationRef = useRef(0);

  useEffect(() => {
    fetch("/api/documents")
      .then((r) => {
        if (!r.ok) throw new Error("Failed");
        return r.json();
      })
      .then((data) => setDocuments(data))
      .catch(() => {})
      .finally(() => setDocsLoading(false));
  }, []);

  const doc = documents.find((d) => d.id === documentType) ?? null;

  function handleUpdate(response: ChatResponse) {
    if (response.documentType && response.documentType !== documentType) {
      setDocumentType(response.documentType);
      if (documentType !== null) {
        setSavedId(null);
      }
    }
    if (response.fields && Object.keys(response.fields).length > 0) {
      setValues((prev) => mergeValues(prev, response.fields));
    }
    setMissing(response.missing ?? []);
    setDirty(true);
    setSaveError("");
  }

  const prevMsgCountRef = useRef(messages.length);
  useEffect(() => {
    if (messages.length > prevMsgCountRef.current && messages.length > 1) {
      setDirty(true);
    }
    prevMsgCountRef.current = messages.length;
  }, [messages]);

  async function handleSave() {
    if (!documentType || saving) return;
    const gen = generationRef.current;
    setSaving(true);
    setSaveError("");
    try {
      const payload = { documentType, values, messages };
      const url = savedId
        ? `/api/saved-documents/${savedId}`
        : "/api/saved-documents";
      const method = savedId ? "PUT" : "POST";
      const resp = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (gen !== generationRef.current) return;
      if (resp.status === 401) {
        expire();
        return;
      }
      if (!resp.ok) {
        setSaveError("Could not save document");
        return;
      }
      const data = await resp.json();
      setSavedId(data.id);
      setDirty(false);
    } catch {
      if (gen === generationRef.current) {
        setSaveError("Could not save document");
      }
    } finally {
      setSaving(false);
    }
  }

  const loadDocument = useCallback(
    async (id: number) => {
      if (dirty && !window.confirm("You have unsaved changes. Discard them?"))
        return;
      try {
        const resp = await fetch(`/api/saved-documents/${id}`);
        if (resp.status === 401) {
          expire();
          return;
        }
        if (!resp.ok) return;
        const data = await resp.json();
        generationRef.current += 1;
        setDocumentType(data.documentType);
        setValues(data.values);
        setMissing(data.missing ?? []);
        setMessages(data.messages);
        setSavedId(data.id);
        setDirty(false);
        setSaveError("");
        setSessionKey((k) => k + 1);
      } catch {
        // keep current state
      }
    },
    [dirty, expire],
  );

  function newDocument() {
    if (dirty && !window.confirm("You have unsaved changes. Discard them?"))
      return;
    generationRef.current += 1;
    setDocumentType(null);
    setValues({});
    setMissing([]);
    setMessages([GREETING]);
    setSavedId(null);
    setDirty(false);
    setSaveError("");
    setSessionKey((k) => k + 1);
  }

  function handleSignOut() {
    if (dirty && !window.confirm("You have unsaved changes. Sign out anyway?"))
      return;
    signOut();
  }

  function handlePrint() {
    window.print();
  }

  const saveLabel = saving
    ? "Saving..."
    : !dirty && savedId
      ? "Saved"
      : "Save";

  return (
    <div className="flex flex-col h-dvh print:block print:h-auto">
      <header className="no-print bg-primary text-white px-4 sm:px-6 py-3 flex items-center justify-between gap-2 shrink-0">
        <div className="min-w-0">
          <h1 className="text-lg font-bold tracking-tight">Prelegal</h1>
          <p className="text-sm text-white/80 truncate">
            {doc ? doc.name : "AI Legal Document Drafting"}
          </p>
        </div>
        <div className="flex items-center gap-2 flex-wrap justify-end">
          <button
            onClick={() => setDrawerOpen(true)}
            className="px-3 py-1.5 text-sm bg-white/10 hover:bg-white/20 rounded-lg transition-all cursor-pointer"
          >
            My Documents
          </button>
          {documentType && (
            <button
              onClick={handleSave}
              disabled={saving || (!dirty && !!savedId)}
              className="px-3 py-1.5 text-sm bg-secondary hover:opacity-90 rounded-lg transition-all disabled:opacity-50 cursor-pointer font-medium"
            >
              {saveLabel}
            </button>
          )}
          <button
            onClick={handlePrint}
            disabled={!doc || missing.length > 0}
            className="px-3 py-1.5 text-sm bg-white text-primary font-medium rounded-lg hover:bg-white/90 transition-all disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
          >
            Download PDF
          </button>
          <div className="flex items-center gap-2 ml-1 pl-2">
            <span className="text-sm text-white/80 hidden sm:inline">
              {user?.name}
            </span>
            <button
              onClick={handleSignOut}
              className="px-2 py-1.5 text-xs text-white/70 hover:text-white transition-colors cursor-pointer"
            >
              Sign out
            </button>
          </div>
        </div>
      </header>

      {saveError && (
        <div className="no-print px-4 py-2 bg-red-50 text-red-700 text-sm text-center">
          {saveError}
        </div>
      )}

      <main className="flex-1 min-h-0 overflow-y-auto lg:overflow-hidden lg:grid lg:grid-cols-[minmax(360px,2fr)_3fr] print:block print:overflow-visible">
        <section className="no-print h-[60dvh] lg:h-auto min-h-0 flex flex-col">
          <DocumentChat
            key={sessionKey}
            documentType={documentType}
            values={values}
            messages={messages}
            setMessages={setMessages}
            onUpdate={handleUpdate}
          />
        </section>

        <section className="bg-gray-50 lg:min-h-0 lg:overflow-y-auto print:overflow-visible print:bg-white print:p-0">
          <div className="p-6 print:p-0">
            {doc ? (
              <>
                {missing.length > 0 && (
                  <div className="no-print mb-4 px-4 py-2.5 bg-accent/10 text-sm text-foreground rounded-lg">
                    <span className="font-medium">Still needed:</span>{" "}
                    {missing.join(", ")}
                  </div>
                )}
                <DocumentPreview doc={doc} values={values} />
              </>
            ) : (
              <div className="py-12">
                <div className="text-center mb-8">
                  <p className="text-lg font-medium text-foreground mb-2">
                    Welcome to Prelegal
                  </p>
                  <p className="text-sm text-muted">
                    Tell the AI assistant what kind of agreement you need and it
                    will guide you through the drafting process.
                  </p>
                </div>
                {docsLoading ? (
                  <div className="grid gap-3 sm:grid-cols-2 max-w-2xl mx-auto">
                    {[1, 2, 3, 4, 5, 6].map((i) => (
                      <div
                        key={i}
                        className="bg-white rounded-lg p-4 shadow-sm animate-pulse"
                      >
                        <div className="h-4 bg-gray-200 rounded w-3/4 mb-2" />
                        <div className="h-3 bg-gray-100 rounded w-full" />
                      </div>
                    ))}
                  </div>
                ) : (
                  documents.length > 0 && (
                    <div className="grid gap-3 sm:grid-cols-2 max-w-2xl mx-auto">
                      {documents.map((d) => (
                        <div
                          key={d.id}
                          className="bg-white rounded-lg p-4 shadow-sm hover:shadow-md transition-shadow"
                        >
                          <p className="text-sm font-medium text-foreground">
                            {d.name}
                          </p>
                          <p className="text-xs text-muted mt-1 line-clamp-2">
                            {d.description}
                          </p>
                        </div>
                      ))}
                    </div>
                  )
                )}
              </div>
            )}
          </div>
        </section>
      </main>

      <footer className="no-print bg-foreground text-white/60 text-center text-xs py-3 shrink-0 space-y-1">
        <p>
          Documents should be considered draft and are subject to legal review.
        </p>
        <p>
          Based on Common Paper standard agreements, licensed under CC BY 4.0.
        </p>
      </footer>

      {drawerOpen && (
        <SavedDocumentsDrawer
          currentDocId={savedId}
          onClose={() => setDrawerOpen(false)}
          onSelect={loadDocument}
          onNew={newDocument}
        />
      )}
    </div>
  );
}
