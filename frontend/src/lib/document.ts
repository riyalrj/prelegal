import type { DocumentDef, Values } from "@/types/document";

export function localToday(): string {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
}

export function mergeValues(current: Values, updates: Values): Values {
  const next = { ...current };
  for (const [key, val] of Object.entries(updates)) {
    if (val !== null && val !== undefined && val !== "") {
      next[key] = val;
    }
  }
  return next;
}

export function getMissingFields(
  doc: DocumentDef | null,
  values: Values,
): string[] {
  if (!doc) return [];
  return doc.fields
    .filter((f) => f.required && !values[f.key]?.trim())
    .map((f) => f.label);
}

export function formatDate(iso: string): string {
  if (!iso) return "";
  try {
    const [y, m, d] = iso.split("-").map(Number);
    const dt = new Date(y, m - 1, d);
    return dt.toLocaleDateString("en-US", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  } catch {
    return iso;
  }
}
