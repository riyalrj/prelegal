export interface FieldDef {
  key: string;
  label: string;
  kind: "text" | "date";
  required: boolean;
  hint: string;
}

export interface DocumentDef {
  id: string;
  name: string;
  description: string;
  party1Role: string;
  party2Role: string;
  fields: FieldDef[];
  version: string;
  sourceUrl: string;
}

export type Values = Record<string, string>;

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ChatResponse {
  reply: string;
  documentType: string | null;
  fields: Values;
  missing: string[];
}

export interface User {
  id: number;
  name: string;
  email: string;
}

export interface SavedDocumentSummary {
  id: number;
  documentType: string;
  title: string;
  createdAt: string;
  updatedAt: string;
}

export interface SavedDocument extends SavedDocumentSummary {
  values: Values;
  messages: ChatMessage[];
  missing: string[];
}
