"use client";

import { NDAFormData } from "@/types/nda";

interface NDADocumentProps {
  data: NDAFormData;
}

function formatDate(dateStr: string): string {
  if (!dateStr) return "___________";
  const d = new Date(dateStr + "T00:00:00");
  return d.toLocaleDateString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

function Blank({ value }: { value: string }) {
  if (value.trim()) {
    return <strong>{value}</strong>;
  }
  return <span className="text-muted">___________</span>;
}

export function NDADocument({ data }: NDADocumentProps) {
  const mndaTermText =
    data.mndaTermType === "expires"
      ? `${data.mndaTermYears} year(s) from the Effective Date`
      : "continuing until terminated in accordance with the terms of this MNDA";

  const confidentialityTermText =
    data.confidentialityTermType === "years"
      ? `${data.confidentialityTermYears} year(s) from the Effective Date, but in the case of trade secrets until Confidential Information is no longer considered a trade secret under applicable laws`
      : "in perpetuity";

  return (
    <div className="nda-document bg-white border border-border rounded-lg shadow-sm p-8 sm:p-12 max-w-[800px] mx-auto text-[14px] leading-relaxed text-foreground">
      <div className="text-center mb-10">
        <h1 className="text-2xl font-bold mb-1">
          Mutual Non-Disclosure Agreement
        </h1>
        <p className="text-sm text-muted">Cover Page</p>
      </div>

      <section className="mb-8">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-muted mb-1">
          Using This Agreement
        </h2>
        <p className="text-sm">
          This Mutual Non-Disclosure Agreement (the &quot;MNDA&quot;) consists
          of: (1) this Cover Page and (2) the Common Paper Mutual NDA Standard
          Terms Version 1.1 (&quot;Standard Terms&quot;). Any modifications of
          the Standard Terms should be made on the Cover Page, which will
          control over conflicts with the Standard Terms.
        </p>
      </section>

      <section className="mb-6">
        <h2 className="font-semibold mb-1">Purpose</h2>
        <p className="text-sm italic text-muted mb-1">
          How Confidential Information may be used
        </p>
        <p>{data.purpose}</p>
      </section>

      <section className="mb-6">
        <h2 className="font-semibold mb-1">Effective Date</h2>
        <p>{formatDate(data.effectiveDate)}</p>
      </section>

      <section className="mb-6">
        <h2 className="font-semibold mb-1">MNDA Term</h2>
        <p className="text-sm italic text-muted mb-1">
          The length of this MNDA
        </p>
        <p>
          {data.mndaTermType === "expires" ? (
            <>
              Expires <strong>{data.mndaTermYears} year(s)</strong> from
              Effective Date.
            </>
          ) : (
            <>Continues until terminated in accordance with the terms of the MNDA.</>
          )}
        </p>
      </section>

      <section className="mb-6">
        <h2 className="font-semibold mb-1">Term of Confidentiality</h2>
        <p className="text-sm italic text-muted mb-1">
          How long Confidential Information is protected
        </p>
        <p>
          {data.confidentialityTermType === "years" ? (
            <>
              <strong>{data.confidentialityTermYears} year(s)</strong> from
              Effective Date, but in the case of trade secrets until
              Confidential Information is no longer considered a trade secret
              under applicable laws.
            </>
          ) : (
            <>In perpetuity.</>
          )}
        </p>
      </section>

      <section className="mb-6">
        <h2 className="font-semibold mb-1">Governing Law & Jurisdiction</h2>
        <p>
          Governing Law: <Blank value={data.governingLaw} />
        </p>
        <p>
          Jurisdiction:{" "}
          <Blank value={data.jurisdiction} />
        </p>
      </section>

      {data.modifications.trim() && (
        <section className="mb-6">
          <h2 className="font-semibold mb-1">MNDA Modifications</h2>
          <p>{data.modifications}</p>
        </section>
      )}

      <section className="mb-10">
        <p className="text-sm mb-4">
          By signing this Cover Page, each party agrees to enter into this MNDA
          as of the Effective Date.
        </p>
        <div className="grid grid-cols-2 gap-8">
          {[
            { label: "Party 1", party: data.party1 },
            { label: "Party 2", party: data.party2 },
          ].map(({ label, party }) => (
            <div key={label} className="border border-border rounded-lg p-4">
              <h3 className="font-semibold text-sm text-primary mb-3">
                {label}
              </h3>
              <div className="space-y-3 text-sm">
                <div>
                  <span className="text-muted text-xs">Signature</span>
                  <div className="border-b border-border h-8" />
                </div>
                <div>
                  <span className="text-muted text-xs">Print Name</span>
                  <div className="font-medium">
                    {party.name || "___________"}
                  </div>
                </div>
                <div>
                  <span className="text-muted text-xs">Title</span>
                  <div>{party.title || "___________"}</div>
                </div>
                <div>
                  <span className="text-muted text-xs">Company</span>
                  <div>{party.company || "___________"}</div>
                </div>
                <div>
                  <span className="text-muted text-xs">Notice Address</span>
                  <div>{party.noticeAddress || "___________"}</div>
                </div>
                <div>
                  <span className="text-muted text-xs">Date</span>
                  <div className="border-b border-border h-6" />
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      <hr className="my-10 border-border" />

      <div className="text-center mb-6">
        <h2 className="text-xl font-bold mb-1">Standard Terms</h2>
      </div>

      <div className="space-y-4 text-sm [&_strong]:font-semibold">
        <p>
          <strong>1. Introduction.</strong> This Mutual Non-Disclosure Agreement
          (which incorporates these Standard Terms and the Cover Page (defined
          above)) (&quot;<strong>MNDA</strong>&quot;) allows each party (&quot;
          <strong>Disclosing Party</strong>&quot;) to disclose or make available
          information in connection with the{" "}
          <em>{data.purpose || "Purpose"}</em> which (1) the Disclosing Party
          identifies to the receiving party (&quot;
          <strong>Receiving Party</strong>&quot;) as &quot;confidential&quot;,
          &quot;proprietary&quot;, or the like or (2) should be reasonably
          understood as confidential or proprietary due to its nature and the
          circumstances of its disclosure (&quot;
          <strong>Confidential Information</strong>&quot;). Each party&apos;s
          Confidential Information also includes the existence and status of the
          parties&apos; discussions and information on the Cover Page.
          Confidential Information includes technical or business information,
          product designs or roadmaps, requirements, pricing, security and
          compliance documentation, technology, inventions and know-how. To use
          this MNDA, the parties must complete and sign a cover page
          incorporating these Standard Terms (&quot;
          <strong>Cover Page</strong>&quot;). Each party is identified on the
          Cover Page and capitalized terms have the meanings given herein or on
          the Cover Page.
        </p>

        <p>
          <strong>2. Use and Protection of Confidential Information.</strong> The
          Receiving Party shall: (a) use Confidential Information solely for the{" "}
          <em>{data.purpose || "Purpose"}</em>; (b) not disclose Confidential
          Information to third parties without the Disclosing Party&apos;s prior
          written approval, except that the Receiving Party may disclose
          Confidential Information to its employees, agents, advisors,
          contractors and other representatives having a reasonable need to know
          for the <em>{data.purpose || "Purpose"}</em>, provided these
          representatives are bound by confidentiality obligations no less
          protective of the Disclosing Party than the applicable terms in this
          MNDA and the Receiving Party remains responsible for their compliance
          with this MNDA; and (c) protect Confidential Information using at
          least the same protections the Receiving Party uses for its own similar
          information but no less than a reasonable standard of care.
        </p>

        <p>
          <strong>3. Exceptions.</strong> The Receiving Party&apos;s obligations
          in this MNDA do not apply to information that it can demonstrate: (a)
          is or becomes publicly available through no fault of the Receiving
          Party; (b) it rightfully knew or possessed prior to receipt from the
          Disclosing Party without confidentiality restrictions; (c) it
          rightfully obtained from a third party without confidentiality
          restrictions; or (d) it independently developed without using or
          referencing the Confidential Information.
        </p>

        <p>
          <strong>4. Disclosures Required by Law.</strong> The Receiving Party
          may disclose Confidential Information to the extent required by law,
          regulation or regulatory authority, subpoena or court order, provided
          (to the extent legally permitted) it provides the Disclosing Party
          reasonable advance notice of the required disclosure and reasonably
          cooperates, at the Disclosing Party&apos;s expense, with the
          Disclosing Party&apos;s efforts to obtain confidential treatment for
          the Confidential Information.
        </p>

        <p>
          <strong>5. Term and Termination.</strong> This MNDA commences on{" "}
          <em>{formatDate(data.effectiveDate)}</em> and expires at the end of
          the <em>{mndaTermText}</em>. Either party may terminate this MNDA for
          any or no reason upon written notice to the other party. The Receiving
          Party&apos;s obligations relating to Confidential Information will
          survive for the <em>{confidentialityTermText}</em>, despite any
          expiration or termination of this MNDA.
        </p>

        <p>
          <strong>
            6. Return or Destruction of Confidential Information.
          </strong>{" "}
          Upon expiration or termination of this MNDA or upon the Disclosing
          Party&apos;s earlier request, the Receiving Party will: (a) cease
          using Confidential Information; (b) promptly after the Disclosing
          Party&apos;s written request, destroy all Confidential Information in
          the Receiving Party&apos;s possession or control or return it to the
          Disclosing Party; and (c) if requested by the Disclosing Party,
          confirm its compliance with these obligations in writing. As an
          exception to subsection (b), the Receiving Party may retain
          Confidential Information in accordance with its standard backup or
          record retention policies or as required by law, but the terms of this
          MNDA will continue to apply to the retained Confidential Information.
        </p>

        <p>
          <strong>7. Proprietary Rights.</strong> The Disclosing Party retains
          all of its intellectual property and other rights in its Confidential
          Information and its disclosure to the Receiving Party grants no license
          under such rights.
        </p>

        <p>
          <strong>8. Disclaimer.</strong> ALL CONFIDENTIAL INFORMATION IS
          PROVIDED &quot;AS IS&quot;, WITH ALL FAULTS, AND WITHOUT WARRANTIES,
          INCLUDING THE IMPLIED WARRANTIES OF TITLE, MERCHANTABILITY AND FITNESS
          FOR A PARTICULAR PURPOSE.
        </p>

        <p>
          <strong>9. Governing Law and Jurisdiction.</strong> This MNDA and all
          matters relating hereto are governed by, and construed in accordance
          with, the laws of the State of{" "}
          <Blank value={data.governingLaw} />, without regard to the conflict
          of laws provisions of such state. Any legal suit, action, or
          proceeding relating to this MNDA must be instituted in the federal or
          state courts located in <Blank value={data.jurisdiction} />. Each
          party irrevocably submits to the exclusive jurisdiction of such
          courts.
        </p>

        <p>
          <strong>10. Equitable Relief.</strong> A breach of this MNDA may cause
          irreparable harm for which monetary damages are an insufficient
          remedy. Upon a breach of this MNDA, the Disclosing Party is entitled
          to seek appropriate equitable relief, including an injunction, in
          addition to its other remedies.
        </p>

        <p>
          <strong>11. General.</strong> Neither party has an obligation under
          this MNDA to disclose Confidential Information to the other or proceed
          with any proposed transaction. Neither party may assign this MNDA
          without the prior written consent of the other party, except that
          either party may assign this MNDA in connection with a merger,
          reorganization, acquisition or other transfer of all or substantially
          all its assets or voting securities. Any assignment in violation of
          this Section is null and void. This MNDA will bind and inure to the
          benefit of each party&apos;s permitted successors and assigns. Waivers
          must be signed by the waiving party&apos;s authorized representative
          and cannot be implied from conduct. If any provision of this MNDA is
          held unenforceable, it will be limited to the minimum extent necessary
          so the rest of this MNDA remains in effect. This MNDA (including the
          Cover Page) constitutes the entire agreement of the parties with
          respect to its subject matter, and supersedes all prior and
          contemporaneous understandings, agreements, representations, and
          warranties, whether written or oral, regarding such subject matter.
          This MNDA may only be amended, modified, waived, or supplemented by an
          agreement in writing signed by both parties. Notices, requests and
          approvals under this MNDA must be sent in writing to the email or
          postal addresses on the Cover Page and are deemed delivered on receipt.
          This MNDA may be executed in counterparts, including electronic copies,
          each of which is deemed an original and which together form the same
          agreement.
        </p>
      </div>

      <p className="text-xs text-muted text-center mt-8">
        Common Paper Mutual Non-Disclosure Agreement (Version 1.1) free to use
        under CC BY 4.0.
      </p>
    </div>
  );
}
