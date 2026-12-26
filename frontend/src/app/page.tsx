"use client";

import { useState } from "react";
import { NDAFormData, DEFAULT_FORM_DATA } from "@/types/nda";
import { NDAForm } from "@/components/NDAForm";
import { NDADocument } from "@/components/NDADocument";

export default function Home() {
  const [formData, setFormData] = useState<NDAFormData>(DEFAULT_FORM_DATA);
  const [showPreview, setShowPreview] = useState(false);

  function handlePrint() {
    window.print();
  }

  return (
    <div className="flex flex-col min-h-screen">
      <header className="no-print bg-primary text-white px-6 py-4 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold tracking-tight">Prelegal</h1>
          <p className="text-sm text-white">Mutual NDA Creator</p>
        </div>
        {showPreview && (
          <div className="flex gap-3">
            <button
              onClick={() => setShowPreview(false)}
              className="px-4 py-2 text-sm border border-white/30 rounded-md hover:bg-white/10 transition-colors cursor-pointer"
            >
              Edit
            </button>
            <button
              onClick={handlePrint}
              className="px-4 py-2 text-sm bg-white text-primary font-medium rounded-md hover:bg-white/90 transition-colors cursor-pointer"
            >
              Download PDF
            </button>
          </div>
        )}
      </header>

      <main className="flex-1">
        {!showPreview ? (
          <div className="max-w-3xl mx-auto px-6 py-8">
            <div className="mb-8">
              <h2 className="text-2xl font-bold text-foreground">
                Create a Mutual NDA
              </h2>
              <p className="mt-1 text-muted">
                Fill in the details below to generate your Non-Disclosure
                Agreement.
              </p>
            </div>
            <NDAForm
              data={formData}
              onChange={setFormData}
              onSubmit={() => setShowPreview(true)}
            />
          </div>
        ) : (
          <div className="max-w-4xl mx-auto px-6 py-8">
            <NDADocument data={formData} />
          </div>
        )}
      </main>

      <footer className="no-print bg-foreground text-white/60 text-center text-xs py-3">
        Based on the Common Paper Mutual NDA Standard Terms (Version 1.1),
        licensed under CC BY 4.0.
      </footer>
    </div>
  );
}
