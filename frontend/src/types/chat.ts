export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface PartyUpdate {
  name?: string | null;
  title?: string | null;
  company?: string | null;
  noticeAddress?: string | null;
}

export interface NDAFieldUpdates {
  purpose?: string | null;
  effectiveDate?: string | null;
  mndaTermType?: "expires" | "until_terminated" | null;
  mndaTermYears?: number | null;
  confidentialityTermType?: "years" | "perpetuity" | null;
  confidentialityTermYears?: number | null;
  governingLaw?: string | null;
  jurisdiction?: string | null;
  modifications?: string | null;
  clearModifications?: boolean;
  party1?: PartyUpdate | null;
  party2?: PartyUpdate | null;
}

export interface ChatResponse {
  reply: string;
  fields: NDAFieldUpdates;
}
