import type { NDAFormData, PartyInfo } from "@/types/nda";
import type { NDAFieldUpdates, PartyUpdate } from "@/types/chat";

function provided<T extends Record<string, unknown>>(
  obj: T,
): Partial<T> {
  return Object.fromEntries(
    Object.entries(obj).filter(
      ([, v]) => v !== null && v !== undefined,
    ),
  ) as Partial<T>;
}

function mergeParty(current: PartyInfo, update: PartyUpdate | null | undefined): PartyInfo {
  if (!update) return current;
  return { ...current, ...provided(update as Record<string, unknown>) } as PartyInfo;
}

export function mergeFields(
  current: NDAFormData,
  updates: NDAFieldUpdates,
): NDAFormData {
  const { party1, party2, clearModifications, ...top } = updates;
  const next: NDAFormData = {
    ...current,
    ...provided(top as Record<string, unknown>),
    party1: mergeParty(current.party1, party1),
    party2: mergeParty(current.party2, party2),
  } as NDAFormData;
  if (clearModifications && !top.modifications) {
    next.modifications = "";
  }
  return next;
}

const REQUIRED: { path: (d: NDAFormData) => string; label: string }[] = [
  { path: (d) => d.party1.name, label: "Party 1 name" },
  { path: (d) => d.party1.company, label: "Party 1 company" },
  { path: (d) => d.party2.name, label: "Party 2 name" },
  { path: (d) => d.party2.company, label: "Party 2 company" },
  { path: (d) => d.governingLaw, label: "Governing law" },
  { path: (d) => d.jurisdiction, label: "Jurisdiction" },
];

export function getMissingFields(data: NDAFormData): string[] {
  return REQUIRED.filter(({ path }) => !path(data).trim()).map(({ label }) => label);
}
