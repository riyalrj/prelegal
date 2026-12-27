"use client";

import { useState, useEffect } from "react";
import type { DocumentDef, Values, ChatResponse } from "@/types/document";
import { DocumentChat } from "@/components/DocumentChat";
import { DocumentPreview } from "@/components/DocumentPreview";
import { mergeValues } from "@/lib/document";

export default function Home() {
  const [documents, setDocuments] = useState<DocumentDef[]>([]);
  const [documentType, setDocumentType] = useState<string | null>(null);
  const [values, setValues] = useState<Values>({});
  const [missing, setMissing] = useState<string[]>([]);

  useEffect(() => {
    fetch("/api/documents")
      .then((r) => r.json())
      .then((data) => setDocuments(data))
      .catch(() => {});
  }, []);

  const doc = documents.find((d) => d.id === documentType) ?? null;

  function handleUpdate(response: ChatResponse) {
    if (response.documentType) {
      setDocumentType(response.documentType);
    }
    if (response.fields && Object.keys(response.fields).length > 0) {
      setValues((prev) => mergeValues(prev, response.fields));
    }
    setMissing(response.missing ?? []);
  }

  function handlePrint() {
    window.print();
  }

  return (
    <div className="flex flex-col h-dvh print:block print:h-auto">
      <header className="no-print bg-primary text-white px-6 py-4 flex items-center justify-between shrink-0">
        <div>
          <h1 className="text-xl font-bold tracking-tight">Prelegal</h1>
          <p className="text-sm text-white">
            {doc ? doc.name : "AI Legal Document Drafting"}
          </p>
        </div>
        <button
          onClick={handlePrint}
          disabled={!doc || missing.length > 0}
          className="px-4 py-2 text-sm bg-white text-primary font-medium rounded-md hover:bg-white/90 transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
        >
          Download PDF
        </button>
      </header>

      <main className="flex-1 min-h-0 overflow-y-auto lg:overflow-hidden lg:grid lg:grid-cols-[minmax(360px,2fr)_3fr] print:block print:overflow-visible">
        <section className="no-print h-[60dvh] lg:h-auto min-h-0 flex flex-col">
          <DocumentChat
            documentType={documentType}
            values={values}
            onUpdate={handleUpdate}
          />
        </section>

        <section className="bg-gray-50 lg:min-h-0 lg:overflow-y-auto print:overflow-visible print:bg-white print:p-0">
          <div className="p-6">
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
              <div className="text-center py-16 text-muted">
                <p className="text-lg font-medium text-foreground mb-2">
                  Welcome to Prelegal
                </p>
                <p className="text-sm mb-6">
                  Tell the AI assistant what kind of agreement you need and
                  it will guide you through the drafting process.
                </p>
                {documents.length > 0 && (
                  <div className="text-left max-w-md mx-auto">
                    <p className="text-xs font-medium text-foreground mb-2">
                      Available documents:
                    </p>
                    <ul className="text-xs space-y-1">
                      {documents.map((d) => (
                        <li key={d.id}>
                          <span className="font-medium">{d.name}</span>
                          <span className="text-muted">
                            {" "}
                            -- {d.description}
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        </section>
      </main>

      <footer className="no-print bg-foreground text-white/60 text-center text-xs py-3 shrink-0">
        Based on Common Paper standard agreements, licensed under CC BY 4.0.
      </footer>
    </div>
  );
}
