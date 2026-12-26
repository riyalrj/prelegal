"use client";

import {
  NDAFormData,
  PartyInfo,
  TermType,
  ConfidentialityTermType,
} from "@/types/nda";

interface NDAFormProps {
  data: NDAFormData;
  onChange: (data: NDAFormData) => void;
  onSubmit: () => void;
}

function inputClass() {
  return "w-full px-3 py-2 border border-border rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-primary-light focus:border-transparent";
}

function labelClass() {
  return "block text-sm font-medium text-foreground mb-1";
}

function PartyFields({
  label,
  party,
  onChange,
}: {
  label: string;
  party: PartyInfo;
  onChange: (p: PartyInfo) => void;
}) {
  return (
    <fieldset className="border border-border rounded-lg p-4">
      <legend className="text-sm font-semibold text-primary px-2">
        {label}
      </legend>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className={labelClass()}>Full Name</label>
          <input
            type="text"
            className={inputClass()}
            value={party.name}
            onChange={(e) => onChange({ ...party, name: e.target.value })}
            placeholder="Jane Smith"
          />
        </div>
        <div>
          <label className={labelClass()}>Title</label>
          <input
            type="text"
            className={inputClass()}
            value={party.title}
            onChange={(e) => onChange({ ...party, title: e.target.value })}
            placeholder="CEO"
          />
        </div>
        <div>
          <label className={labelClass()}>Company</label>
          <input
            type="text"
            className={inputClass()}
            value={party.company}
            onChange={(e) => onChange({ ...party, company: e.target.value })}
            placeholder="Acme Corp"
          />
        </div>
        <div>
          <label className={labelClass()}>Notice Address</label>
          <input
            type="text"
            className={inputClass()}
            value={party.noticeAddress}
            onChange={(e) =>
              onChange({ ...party, noticeAddress: e.target.value })
            }
            placeholder="jane@acme.com"
          />
        </div>
      </div>
    </fieldset>
  );
}

export function NDAForm({ data, onChange, onSubmit }: NDAFormProps) {
  function update(partial: Partial<NDAFormData>) {
    onChange({ ...data, ...partial });
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    onSubmit();
  }

  const isValid =
    data.party1.name.trim() !== "" &&
    data.party1.company.trim() !== "" &&
    data.party2.name.trim() !== "" &&
    data.party2.company.trim() !== "" &&
    data.governingLaw.trim() !== "" &&
    data.jurisdiction.trim() !== "";

  return (
    <form onSubmit={handleSubmit} className="space-y-8">
      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-foreground border-b border-border pb-2">
          Agreement Details
        </h3>

        <div>
          <label className={labelClass()}>Purpose</label>
          <p className="text-xs text-muted mb-1">
            How Confidential Information may be used
          </p>
          <textarea
            className={inputClass() + " resize-none"}
            rows={2}
            value={data.purpose}
            onChange={(e) => update({ purpose: e.target.value })}
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className={labelClass()}>Effective Date</label>
            <input
              type="date"
              className={inputClass()}
              value={data.effectiveDate}
              onChange={(e) => update({ effectiveDate: e.target.value })}
            />
          </div>
        </div>

        <div>
          <label className={labelClass()}>MNDA Term</label>
          <p className="text-xs text-muted mb-2">
            The length of this agreement
          </p>
          <div className="flex flex-col gap-2">
            <label className="flex items-center gap-2 text-sm cursor-pointer">
              <input
                type="radio"
                name="mndaTermType"
                checked={data.mndaTermType === "expires"}
                onChange={() =>
                  update({ mndaTermType: "expires" as TermType })
                }
              />
              <span>
                Expires after{" "}
                <input
                  type="number"
                  min={1}
                  max={10}
                  className="w-16 px-2 py-1 border border-border rounded text-sm text-center"
                  value={data.mndaTermYears}
                  onChange={(e) =>
                    update({ mndaTermYears: parseInt(e.target.value) || 1 })
                  }
                  disabled={data.mndaTermType !== "expires"}
                />{" "}
                year(s) from Effective Date
              </span>
            </label>
            <label className="flex items-center gap-2 text-sm cursor-pointer">
              <input
                type="radio"
                name="mndaTermType"
                checked={data.mndaTermType === "until_terminated"}
                onChange={() =>
                  update({
                    mndaTermType: "until_terminated" as TermType,
                  })
                }
              />
              <span>Continues until terminated</span>
            </label>
          </div>
        </div>

        <div>
          <label className={labelClass()}>Term of Confidentiality</label>
          <p className="text-xs text-muted mb-2">
            How long Confidential Information is protected
          </p>
          <div className="flex flex-col gap-2">
            <label className="flex items-center gap-2 text-sm cursor-pointer">
              <input
                type="radio"
                name="confidentialityTermType"
                checked={data.confidentialityTermType === "years"}
                onChange={() =>
                  update({
                    confidentialityTermType:
                      "years" as ConfidentialityTermType,
                  })
                }
              />
              <span>
                <input
                  type="number"
                  min={1}
                  max={10}
                  className="w-16 px-2 py-1 border border-border rounded text-sm text-center"
                  value={data.confidentialityTermYears}
                  onChange={(e) =>
                    update({
                      confidentialityTermYears:
                        parseInt(e.target.value) || 1,
                    })
                  }
                  disabled={data.confidentialityTermType !== "years"}
                />{" "}
                year(s) from Effective Date (trade secrets protected until no
                longer considered a trade secret)
              </span>
            </label>
            <label className="flex items-center gap-2 text-sm cursor-pointer">
              <input
                type="radio"
                name="confidentialityTermType"
                checked={data.confidentialityTermType === "perpetuity"}
                onChange={() =>
                  update({
                    confidentialityTermType:
                      "perpetuity" as ConfidentialityTermType,
                  })
                }
              />
              <span>In perpetuity</span>
            </label>
          </div>
        </div>
      </section>

      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-foreground border-b border-border pb-2">
          Governing Law & Jurisdiction
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className={labelClass()}>Governing Law</label>
            <p className="text-xs text-muted mb-1">State</p>
            <input
              type="text"
              className={inputClass()}
              value={data.governingLaw}
              onChange={(e) => update({ governingLaw: e.target.value })}
              placeholder="Delaware"
            />
          </div>
          <div>
            <label className={labelClass()}>Jurisdiction</label>
            <p className="text-xs text-muted mb-1">City/county and state</p>
            <input
              type="text"
              className={inputClass()}
              value={data.jurisdiction}
              onChange={(e) => update({ jurisdiction: e.target.value })}
              placeholder="New Castle, DE"
            />
          </div>
        </div>
      </section>

      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-foreground border-b border-border pb-2">
          Parties
        </h3>
        <PartyFields
          label="Party 1"
          party={data.party1}
          onChange={(p) => update({ party1: p })}
        />
        <PartyFields
          label="Party 2"
          party={data.party2}
          onChange={(p) => update({ party2: p })}
        />
      </section>

      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-foreground border-b border-border pb-2">
          Modifications
        </h3>
        <div>
          <label className={labelClass()}>
            MNDA Modifications (optional)
          </label>
          <textarea
            className={inputClass() + " resize-none"}
            rows={3}
            value={data.modifications}
            onChange={(e) => update({ modifications: e.target.value })}
            placeholder="List any modifications to the standard terms..."
          />
        </div>
      </section>

      <div className="flex justify-end pt-4">
        <button
          type="submit"
          disabled={!isValid}
          className="px-6 py-3 bg-primary text-white font-medium rounded-md hover:bg-primary-light transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
        >
          Generate NDA
        </button>
      </div>
    </form>
  );
}
