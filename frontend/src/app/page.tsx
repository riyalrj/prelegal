"use client";

import { useState } from "react";
import { NDAFormData, DEFAULT_FORM_DATA } from "@/types/nda";
import { NDAChat } from "@/components/NDAChat";
import { NDADocument } from "@/components/NDADocument";
import { mergeFields, getMissingFields } from "@/lib/nda";
import type { NDAFieldUpdates } from "@/types/chat";

export default function Home() {
  const [formData, setFormData] = useState<NDAFormData>(DEFAULT_FORM_DATA);

  function handleFieldsUpdate(fields: NDAFieldUpdates) {
    setFormData((prev) => mergeFields(prev, fields));
  }

  function handlePrint() {
    window.print();
  }

  const missing = getMissingFields(formData);

  return (
    <div className="flex flex-col h-dvh print:block print:h-auto">
      <header className="no-print bg-primary text-white px-6 py-4 flex items-center justify-between shrink-0">
        <div>
          <h1 className="text-xl font-bold tracking-tight">Prelegal</h1>
          <p className="text-sm text-white">Mutual NDA Creator</p>
        </div>
        <button
          onClick={handlePrint}
          disabled={missing.length > 0}
          className="px-4 py-2 text-sm bg-white text-primary font-medium rounded-md hover:bg-white/90 transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
        >
          Download PDF
        </button>
      </header>

      <main className="flex-1 min-h-0 overflow-y-auto lg:overflow-hidden lg:grid lg:grid-cols-[minmax(360px,2fr)_3fr] print:block print:overflow-visible">
        <section className="no-print h-[60dvh] lg:h-auto min-h-0 flex flex-col">
          <NDAChat data={formData} onFieldsUpdate={handleFieldsUpdate} />
        </section>

        <section className="bg-gray-50 lg:min-h-0 lg:overflow-y-auto print:overflow-visible print:bg-white print:p-0">
          <div className="p-6">
            {missing.length > 0 && (
              <div className="no-print mb-4 px-4 py-2.5 bg-accent/10 text-sm text-foreground rounded-lg">
                <span className="font-medium">Still needed:</span>{" "}
                {missing.join(", ")}
              </div>
            )}
            <NDADocument data={formData} />
          </div>
        </section>
      </main>

      <footer className="no-print bg-foreground text-white/60 text-center text-xs py-3 shrink-0">
        Based on the Common Paper Mutual NDA Standard Terms (Version 1.1),
        licensed under CC BY 4.0.
      </footer>
    </div>
  );
}
