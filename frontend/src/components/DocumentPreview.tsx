"use client";

import type { DocumentDef, Values } from "@/types/document";
import { formatDate } from "@/lib/document";

interface DocumentPreviewProps {
  doc: DocumentDef;
  values: Values;
}

function Blank() {
  return (
    <span className="inline-block w-48 border-b-2 border-gray-300 text-gray-400 text-sm">
      &nbsp;
    </span>
  );
}

function FieldValue({ value, kind }: { value: string; kind: string }) {
  if (!value) return <Blank />;
  if (kind === "date") return <span>{formatDate(value)}</span>;
  return <span className="whitespace-pre-wrap">{value}</span>;
}

function SignatureBlock({
  role,
  values,
  slot,
}: {
  role: string;
  values: Values;
  slot: "party1" | "party2";
}) {
  const name = values[`${slot}_name`] || "";
  const title = values[`${slot}_title`] || "";
  const company = values[`${slot}_company`] || "";
  const notice = values[`${slot}_noticeAddress`] || "";

  return (
    <div className="flex-1 min-w-[200px]" style={{ breakInside: "avoid" }}>
      <h4 className="text-xs font-bold text-muted uppercase tracking-wider mb-3">
        {role}
      </h4>
      <div className="space-y-3 text-sm">
        <div>
          <div className="text-xs text-muted mb-1">Signature</div>
          <div className="border-b border-gray-300 h-8" />
        </div>
        <div>
          <div className="text-xs text-muted mb-1">Print Name</div>
          <div>{name || <Blank />}</div>
        </div>
        <div>
          <div className="text-xs text-muted mb-1">Title</div>
          <div>{title || <Blank />}</div>
        </div>
        <div>
          <div className="text-xs text-muted mb-1">Company</div>
          <div>{company || <Blank />}</div>
        </div>
        <div>
          <div className="text-xs text-muted mb-1">Notice Address</div>
          <div>{notice || <Blank />}</div>
        </div>
        <div>
          <div className="text-xs text-muted mb-1">Date</div>
          <div className="border-b border-gray-300 h-6" />
        </div>
      </div>
    </div>
  );
}

export function DocumentPreview({ doc, values }: DocumentPreviewProps) {
  const nonPartyFields = doc.fields.filter(
    (f) => !f.key.startsWith("party1_") && !f.key.startsWith("party2_"),
  );

  return (
    <div className="legal-document bg-white max-w-[800px] mx-auto rounded-lg shadow-md p-8 sm:p-10">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold text-foreground">{doc.name}</h2>
        <p className="text-sm text-muted mt-1">Cover Page</p>
      </div>

      <div className="mb-6 text-sm text-foreground">
        <p>
          This {doc.name} consists of: (1) this Cover Page and (2) the Common
          Paper {doc.name} Standard Terms
          {doc.version ? ` Version ${doc.version}` : ""}
          {doc.sourceUrl ? (
            <>
              {" "}
              identical to those posted at{" "}
              <a
                href={doc.sourceUrl}
                className="text-primary underline"
                target="_blank"
                rel="noopener noreferrer"
              >
                {doc.sourceUrl.replace("https://", "")}
              </a>
            </>
          ) : null}
          . Any modifications should be made on the Cover Page, which will
          control over conflicts with the Standard Terms.
        </p>
      </div>

      <div className="space-y-4 mb-8">
        {nonPartyFields.map((field) => {
          const val = values[field.key] || "";
          if (!field.required && !val) return null;
          return (
            <div key={field.key}>
              <h3 className="text-sm font-bold text-foreground mb-1">
                {field.label}
              </h3>
              {field.hint && (
                <p className="no-print text-xs text-muted mb-1">{field.hint}</p>
              )}
              <div className="text-sm text-foreground">
                <FieldValue value={val} kind={field.kind} />
              </div>
            </div>
          );
        })}
      </div>

      <div className="border-t border-gray-200 pt-6 mb-6">
        <p className="text-sm text-foreground mb-6">
          By signing this Cover Page, each party agrees to enter into this{" "}
          {doc.name} as of the Effective Date.
        </p>
        <div className="flex gap-8 flex-wrap">
          <SignatureBlock
            role={doc.party1Role}
            values={values}
            slot="party1"
          />
          <SignatureBlock
            role={doc.party2Role}
            values={values}
            slot="party2"
          />
        </div>
      </div>

      <div className="border-t border-gray-200 pt-4 space-y-2 text-xs text-muted text-center">
        <p className="italic">
          This document is a draft and is subject to legal review.
        </p>
        <p>
          Common Paper {doc.name}
          {doc.version ? ` (Version ${doc.version})` : ""} free to use under{" "}
          <a
            href="https://creativecommons.org/licenses/by/4.0/"
            className="text-primary underline"
            target="_blank"
            rel="noopener noreferrer"
          >
            CC BY 4.0
          </a>
          .
        </p>
      </div>
    </div>
  );
}
