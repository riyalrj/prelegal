"""Document registry: definitions for all supported legal document types."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from typing import Any, Literal


@dataclass(frozen=True)
class FieldDef:
    key: str
    label: str
    kind: Literal["text", "date"] = "text"
    required: bool = False
    hint: str = ""
    default: str = ""


@dataclass(frozen=True)
class DocumentDef:
    id: str
    name: str
    description: str
    party1_role: str
    party2_role: str
    fields: tuple[FieldDef, ...]
    version: str = ""
    source_url: str = ""


PARTY_KEYS = ("name", "title", "company", "noticeAddress")

DOCUMENTS: dict[str, DocumentDef] = {}


def _doc(
    id: str,
    name: str,
    description: str,
    party1_role: str,
    party2_role: str,
    fields: tuple[FieldDef, ...],
    version: str = "",
    source_url: str = "",
) -> DocumentDef:
    d = DocumentDef(
        id=id, name=name, description=description,
        party1_role=party1_role, party2_role=party2_role,
        fields=fields, version=version, source_url=source_url,
    )
    DOCUMENTS[id] = d
    return d


_doc(
    id="mutual-nda",
    name="Mutual NDA",
    description="Standard mutual non-disclosure agreement for protecting confidential information shared between two parties.",
    party1_role="Party 1",
    party2_role="Party 2",
    version="1.1",
    source_url="https://commonpaper.com/standards/mutual-nda/1.1",
    fields=(
        FieldDef("purpose", "Purpose", hint="How Confidential Information may be used", default="Evaluating whether to enter into a business relationship with the other party."),
        FieldDef("effectiveDate", "Effective Date", kind="date", default="today"),
        FieldDef("mndaTerm", "MNDA Term", hint="e.g. 'Expires 1 year from Effective Date' or 'Until terminated'", default="Expires 1 year from Effective Date"),
        FieldDef("confidentialityTerm", "Term of Confidentiality", hint="e.g. '1 year from Effective Date' or 'In perpetuity'", default="1 year from Effective Date; trade secrets protected while they remain trade secrets"),
        FieldDef("governingLaw", "Governing Law", required=True, hint="A US state, e.g. Delaware"),
        FieldDef("chosenCourts", "Jurisdiction", required=True, hint="City or county and state, e.g. New Castle, DE"),
        FieldDef("modifications", "Modifications", hint="Changes to the standard terms (optional)"),
    ),
)

_doc(
    id="cloud-service",
    name="Cloud Service Agreement",
    description="Standard agreement for cloud service subscriptions covering access, payment, security, liability, and intellectual property.",
    party1_role="Provider",
    party2_role="Customer",
    version="3.0",
    source_url="https://commonpaper.com/standards/cloud-service-agreement/3.0",
    fields=(
        FieldDef("effectiveDate", "Effective Date", kind="date", default="today"),
        FieldDef("orderDate", "Order Date", kind="date"),
        FieldDef("subscriptionPeriod", "Subscription Period", required=True, hint="e.g. '1 year from Order Date'"),
        FieldDef("nonRenewalNotice", "Non-Renewal Notice Date", hint="e.g. '30 days before end of Subscription Period'"),
        FieldDef("technicalSupport", "Technical Support", hint="Description of support provided"),
        FieldDef("generalCapAmount", "General Cap Amount", required=True, hint="e.g. '$50,000' or 'fees paid in prior 12 months'"),
        FieldDef("providerCoveredClaims", "Provider Covered Claims", hint="Claims Provider indemnifies Customer for"),
        FieldDef("customerCoveredClaims", "Customer Covered Claims", hint="Claims Customer indemnifies Provider for"),
        FieldDef("dpa", "DPA", hint="Reference to a Data Processing Agreement, if any"),
        FieldDef("governingLaw", "Governing Law", required=True, hint="A US state, e.g. Delaware"),
        FieldDef("chosenCourts", "Chosen Courts", required=True, hint="City or county and state for dispute resolution"),
    ),
)

_doc(
    id="design-partner",
    name="Design Partner Agreement",
    description="Agreement for early-access design partnerships, covering product access, feedback, confidentiality, and intellectual property.",
    party1_role="Provider",
    party2_role="Partner",
    version="",
    source_url="",
    fields=(
        FieldDef("effectiveDate", "Effective Date", kind="date", default="today"),
        FieldDef("program", "Program", required=True, hint="Description of the design partner program"),
        FieldDef("term", "Term", required=True, hint="Duration of the partnership, e.g. '6 months'"),
        FieldDef("fees", "Fees", hint="Any fees associated with the program"),
        FieldDef("governingLaw", "Governing Law", required=True, hint="A US state, e.g. Delaware"),
        FieldDef("chosenCourts", "Chosen Courts", required=True, hint="City or county and state for dispute resolution"),
    ),
)

_doc(
    id="sla",
    name="Service Level Agreement",
    description="Standard SLA defining uptime targets, response times, service credits, and remedies for cloud services.",
    party1_role="Provider",
    party2_role="Customer",
    version="2.0",
    source_url="https://commonpaper.com/standards/service-level-agreement/2.0",
    fields=(
        FieldDef("subscriptionPeriod", "Subscription Period", required=True, hint="e.g. '1 year'"),
        FieldDef("targetUptime", "Target Uptime", required=True, hint="e.g. '99.9%'"),
        FieldDef("targetResponseTime", "Target Response Time", required=True, hint="e.g. '4 hours for critical issues'"),
        FieldDef("supportChannel", "Support Channel", required=True, hint="e.g. 'Email and phone during business hours'"),
        FieldDef("uptimeCredit", "Uptime Credit", hint="Credit for missing uptime target, e.g. '10% of monthly fee per 0.1% below target'"),
        FieldDef("responseTimeCredit", "Response Time Credit", hint="Credit for missing response time target"),
        FieldDef("scheduledDowntime", "Scheduled Downtime", hint="e.g. 'Sundays 2-4am ET with 48 hours notice'"),
    ),
)

_doc(
    id="professional-services",
    name="Professional Services Agreement",
    description="Agreement for professional services engagements covering scope of work, payment, deliverables, and liability.",
    party1_role="Provider",
    party2_role="Customer",
    version="",
    source_url="",
    fields=(
        FieldDef("effectiveDate", "Effective Date", kind="date", default="today"),
        FieldDef("sowTerm", "SOW Term", required=True, hint="Duration of the statement of work"),
        FieldDef("deliverables", "Deliverables", required=True, hint="What Provider will deliver"),
        FieldDef("fees", "Fees", required=True, hint="Compensation, e.g. '$10,000/month' or 'T&M at $200/hr'"),
        FieldDef("paymentPeriod", "Payment Period", hint="e.g. 'Net 30 days from invoice'"),
        FieldDef("rejectionPeriod", "Rejection Period", hint="Days to review deliverables, e.g. '10 business days'"),
        FieldDef("resubmissionPeriod", "Resubmission Period", hint="Days for Provider to fix rejected deliverables"),
        FieldDef("customerObligations", "Customer Obligations", hint="What Customer must provide or do"),
        FieldDef("generalCapAmount", "General Cap Amount", hint="e.g. 'fees paid under affected SOW'"),
        FieldDef("securityPolicy", "Security Policy", hint="Reference to Provider's security policy"),
        FieldDef("insuranceMinimums", "Insurance Minimums", hint="Required insurance coverage"),
        FieldDef("dpa", "DPA", hint="Reference to a Data Processing Agreement, if any"),
        FieldDef("governingLaw", "Governing Law", required=True, hint="A US state, e.g. Delaware"),
        FieldDef("chosenCourts", "Chosen Courts", required=True, hint="City or county and state for dispute resolution"),
    ),
)

_doc(
    id="dpa",
    name="Data Processing Agreement",
    description="Agreement governing the processing of personal data, covering processor obligations, data transfers, and compliance with data protection laws.",
    party1_role="Provider",
    party2_role="Customer",
    version="",
    source_url="",
    fields=(
        FieldDef("agreement", "Agreement", required=True, hint="The main agreement this DPA supplements"),
        FieldDef("categoriesPersonalData", "Categories of Personal Data", required=True, hint="Types of personal data being processed"),
        FieldDef("categoriesDataSubjects", "Categories of Data Subjects", required=True, hint="Who the data is about, e.g. 'end users, employees'"),
        FieldDef("natureAndPurpose", "Nature and Purpose of Processing", required=True, hint="Why and how data is processed"),
        FieldDef("durationOfProcessing", "Duration of Processing", required=True, hint="How long processing continues"),
        FieldDef("frequencyOfTransfer", "Frequency of Transfer", hint="How often data is transferred"),
        FieldDef("specialCategoryData", "Special Category Data", hint="Sensitive data types, if any"),
        FieldDef("specialCategorySafeguards", "Special Category Safeguards", hint="Protections for sensitive data"),
        FieldDef("approvedSubprocessors", "Approved Subprocessors", required=True, hint="List of approved subprocessors"),
        FieldDef("governingMemberState", "Governing Member State", required=True, hint="EU/EEA member state whose laws govern"),
        FieldDef("securityPolicy", "Security Policy", hint="Reference to Provider's security policy"),
        FieldDef("providerSecurityContact", "Provider Security Contact", hint="Contact for security matters"),
    ),
)

_doc(
    id="software-license",
    name="Software License Agreement",
    description="Standard agreement for licensing software, covering installation, usage rights, support, payment, and intellectual property.",
    party1_role="Provider",
    party2_role="Customer",
    version="1.1",
    source_url="https://commonpaper.com/standards/software-license-agreement/1.1",
    fields=(
        FieldDef("effectiveDate", "Effective Date", kind="date", default="today"),
        FieldDef("orderDate", "Order Date", kind="date"),
        FieldDef("subscriptionPeriod", "Subscription Period", required=True, hint="e.g. '1 year from Order Date'"),
        FieldDef("nonRenewalNotice", "Non-Renewal Notice Date", hint="e.g. '30 days before end of Subscription Period'"),
        FieldDef("permittedUses", "Permitted Uses", required=True, hint="What Customer may use the Software for"),
        FieldDef("licenseLimits", "License Limits", required=True, hint="e.g. 'Up to 50 seats'"),
        FieldDef("paymentProcess", "Payment Process", hint="How and when to pay"),
        FieldDef("warrantyPeriod", "Warranty Period", hint="e.g. '90 days from delivery'"),
        FieldDef("deletionProcedure", "Deletion Procedure", hint="How Customer deletes data after termination"),
        FieldDef("generalCapAmount", "General Cap Amount", required=True, hint="Liability cap, e.g. 'fees paid in prior 12 months'"),
        FieldDef("additionalWarranties", "Additional Warranties", hint="Extra warranty commitments, if any"),
        FieldDef("governingLaw", "Governing Law", required=True, hint="A US state, e.g. Delaware"),
        FieldDef("chosenCourts", "Chosen Courts", required=True, hint="City or county and state for dispute resolution"),
    ),
)

_doc(
    id="partnership",
    name="Partnership Agreement",
    description="Agreement for business partnerships covering obligations, trademark licensing, payment, confidentiality, and liability.",
    party1_role="Company",
    party2_role="Partner",
    version="1.2",
    source_url="https://commonpaper.com/standards/partnership-agreement/1.2",
    fields=(
        FieldDef("effectiveDate", "Effective Date", kind="date", default="today"),
        FieldDef("endDate", "End Date", required=True, kind="date", hint="When the partnership ends"),
        FieldDef("obligations", "Obligations", required=True, hint="Each party's core obligations"),
        FieldDef("territory", "Territory", hint="Geographic scope, e.g. 'United States'"),
        FieldDef("paymentProcess", "Payment Process", hint="How and when to pay"),
        FieldDef("paymentSchedule", "Payment Schedule", hint="Payment timing and amounts"),
        FieldDef("brandGuidelines", "Brand Guidelines", hint="Reference to brand usage guidelines"),
        FieldDef("generalCapAmount", "General Cap Amount", hint="Liability cap"),
        FieldDef("additionalWarranties", "Additional Warranties", hint="Extra warranty commitments"),
        FieldDef("dpa", "DPA", hint="Reference to a Data Processing Agreement, if any"),
        FieldDef("governingLaw", "Governing Law", required=True, hint="A US state, e.g. Delaware"),
        FieldDef("chosenCourts", "Chosen Courts", required=True, hint="City or county and state for dispute resolution"),
    ),
)

_doc(
    id="pilot",
    name="Pilot Agreement",
    description="Agreement for product pilot or trial periods, covering evaluation access, feedback, limitations, and confidentiality.",
    party1_role="Provider",
    party2_role="Customer",
    version="1.1",
    source_url="https://commonpaper.com/standards/pilot-agreement/1.1",
    fields=(
        FieldDef("effectiveDate", "Effective Date", kind="date", default="today"),
        FieldDef("pilotPeriod", "Pilot Period", required=True, hint="Duration of the pilot, e.g. '30 days'"),
        FieldDef("generalCapAmount", "General Cap Amount", required=True, hint="Liability cap, e.g. '$0' for free pilots"),
        FieldDef("governingLaw", "Governing Law", required=True, hint="A US state, e.g. Delaware"),
        FieldDef("chosenCourts", "Chosen Courts", required=True, hint="City or county and state for dispute resolution"),
    ),
)

_doc(
    id="baa",
    name="Business Associate Agreement",
    description="HIPAA-compliant agreement for business associates handling protected health information (PHI).",
    party1_role="Provider",
    party2_role="Company",
    version="1.0",
    source_url="https://commonpaper.com/standards/business-associate-agreement/1.0",
    fields=(
        FieldDef("agreement", "Agreement", required=True, hint="The main agreement this BAA supplements"),
        FieldDef("baaEffectiveDate", "BAA Effective Date", kind="date", required=True, default="today"),
        FieldDef("breachNotificationPeriod", "Breach Notification Period", required=True, hint="e.g. '60 days after discovery'"),
        FieldDef("limitations", "Limitations", hint="Any additional limitations"),
    ),
)

_doc(
    id="ai-addendum",
    name="AI Addendum",
    description="Addendum for AI-powered services covering model training restrictions, input/output ownership, and AI-specific disclaimers.",
    party1_role="Provider",
    party2_role="Customer",
    version="1.0",
    source_url="https://commonpaper.com/standards/ai-addendum/1.0",
    fields=(
        FieldDef("effectiveDate", "Effective Date", kind="date", default="today"),
        FieldDef("trainingData", "Training Data", hint="What data may be used for training"),
        FieldDef("trainingPurposes", "Training Purposes", hint="Purposes for which training is permitted"),
        FieldDef("trainingRestrictions", "Training Restrictions", hint="Restrictions on model training with customer data"),
        FieldDef("improvementRestrictions", "Improvement Restrictions", hint="Restrictions on using data to improve services"),
    ),
)


def get_document(doc_id: str) -> DocumentDef | None:
    return DOCUMENTS.get(doc_id)


def all_documents() -> list[DocumentDef]:
    return list(DOCUMENTS.values())


def all_field_keys(doc: DocumentDef) -> list[str]:
    keys = [f.key for f in doc.fields]
    for slot in ("party1", "party2"):
        for pk in PARTY_KEYS:
            keys.append(f"{slot}_{pk}")
    return keys


def build_selection_schema() -> dict:
    ids = list(DOCUMENTS.keys())
    return {
        "type": "json_schema",
        "json_schema": {
            "name": "select_document",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "reply": {"type": "string"},
                    "documentType": {"type": ["string", "null"], "enum": [*ids, None]},
                },
                "required": ["reply", "documentType"],
                "additionalProperties": False,
            },
        },
    }


def build_drafting_schema(doc: DocumentDef) -> dict:
    field_props = {}
    for f in doc.fields:
        field_props[f.key] = {"type": ["string", "null"]}
    for slot in ("party1", "party2"):
        for pk in PARTY_KEYS:
            field_props[f"{slot}_{pk}"] = {"type": ["string", "null"]}

    ids = list(DOCUMENTS.keys())
    return {
        "type": "json_schema",
        "json_schema": {
            "name": "draft_document",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "reply": {"type": "string"},
                    "documentType": {"type": ["string", "null"], "enum": [*ids, None]},
                    "fields": {
                        "type": "object",
                        "properties": field_props,
                        "required": list(field_props.keys()),
                        "additionalProperties": False,
                    },
                },
                "required": ["reply", "documentType", "fields"],
                "additionalProperties": False,
            },
        },
    }


def resolve_defaults(doc: DocumentDef, today: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for f in doc.fields:
        if f.default:
            out[f.key] = today if f.default == "today" else f.default
    return out


def clean_field_updates(doc: DocumentDef, raw_fields: dict[str, Any]) -> dict[str, str]:
    valid_keys = set(all_field_keys(doc))
    updates: dict[str, str] = {}
    field_map = {f.key: f for f in doc.fields}

    for key, val in raw_fields.items():
        if key not in valid_keys:
            continue
        if val is None:
            continue
        s = str(val).strip()
        if not s:
            continue
        if len(s) > 2000:
            s = s[:2000]
        if key in field_map and field_map[key].kind == "date":
            try:
                date.fromisoformat(s)
            except ValueError:
                continue
        updates[key] = s
    return updates


def get_missing_required(doc: DocumentDef, values: dict[str, str]) -> list[str]:
    missing = []
    for f in doc.fields:
        if f.required and not values.get(f.key, "").strip():
            missing.append(f.label)
    role_map = {"party1": doc.party1_role, "party2": doc.party2_role}
    for slot, role in role_map.items():
        for pk in ("name", "company"):
            key = f"{slot}_{pk}"
            if not values.get(key, "").strip():
                missing.append(f"{role} {pk}")
    return missing


def build_selection_prompt(catalog_text: str) -> str:
    return f"""You help users draft legal agreements. The user has not yet chosen a document type.

Available document types:
{catalog_text}

Rules:
- Based on what the user describes, set documentType to the best matching document ID.
- If their need is unclear, ask what kind of agreement they need and set documentType to null.
- If they want a document we do not support, explain that it is not available, suggest the closest match from the list above, and ask if they would like to use it.
- Always end your reply with a question.
- Reply in plain text, no markdown. Keep replies brief and conversational.
- Do not give legal advice."""


def build_drafting_prompt(doc: DocumentDef, values: dict[str, str], missing: list[str], today: str, *, first_turn: bool = False) -> str:
    field_lines = []
    for f in doc.fields:
        req = " (required)" if f.required else ""
        hint = f" -- {f.hint}" if f.hint else ""
        field_lines.append(f"- {f.key}: {f.label}{req}{hint}")

    role_map = {"party1": doc.party1_role, "party2": doc.party2_role}
    for slot, role in role_map.items():
        field_lines.append(f"- {slot}_name: {role} signer name (required)")
        field_lines.append(f"- {slot}_title: {role} signer title")
        field_lines.append(f"- {slot}_company: {role} company name (required)")
        field_lines.append(f"- {slot}_noticeAddress: {role} notice address (email or postal)")

    missing_str = ", ".join(missing) if missing else "none"

    return f"""You help a user draft a {doc.name} by chatting with them.
Today's date is {today}.

Fields you can set in your response (use null for no change):
{chr(10).join(field_lines)}

Rules:
- In "fields", set only values the user provided{'in the entire conversation so far' if first_turn else ' or changed in their messages since your last reply'}, or explicitly confirmed. Use null for everything else.
- Never invent names, companies, addresses or other facts. If unsure, ask.
- Dates must be in YYYY-MM-DD format.
- Reply in plain text, no markdown. Keep replies brief and conversational.
- If the user asks for a different type of document, set documentType to the appropriate ID. Otherwise keep documentType as "{doc.id}".
- Do not give legal advice.
- If any required field is still missing, you MUST end your reply with a follow-up question asking about the next one or two missing items.
- When all required fields are filled, tell the user the draft is ready to review and download, and confirm any defaults that were set automatically.

Current field values: {json.dumps(values)}
Required fields still empty: {missing_str}"""
