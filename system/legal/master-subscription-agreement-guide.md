---
title: Guide to the Master Subscription Agreement
format: system/legal-document
format_version: 3
created: 2026-12-10
created_by: springer@1to100.com
updated: 2026-12-10
updated_by: springer@1to100.com
---
# Guide to the Master Subscription Agreement

This guide explains the Master Subscription Agreement in [`master-subscription-agreement.md`](master-subscription-agreement.md): what it is for, how it fits with the other documents in this folder and with this application, the key terms it defines, and why each default lands where it does. It is written for the operator who approves and publishes the set, the person who drafts order forms against it, and a customer's counsel who reads it. It is internal and is never published.

It is not legal advice. Have counsel admitted in the governing jurisdiction review the set before release 1 is published. Section 10 lists the points to raise with them.

## 1. Purpose and Drafting Philosophy

The agreement is the one contract every customer accepts, and a customer accepts it in one way only: by signing an order form. It covers everything the organization sells, in three kinds: Subscription Software, Subscription Services, and One-Time Services. An operator that sells only services uses the same agreement; the software sections simply have nothing to apply to.

The set was drafted to be **balanced**. A vendor-form agreement is usually written to shift risk onto the customer, and a competent procurement team redlines it back to something reasonable. This set starts at reasonable. The intent is that:

- a customer's counsel can read it and find the protections they would otherwise ask for, so most deals sign without a redline;
- the provider keeps what it needs to serve many customers at once: ownership of its technology, the right to update its terms and its products, usage limits, suspension for real risk, and a liability cap it can insure;
- every obligation runs both ways where both parties face the same risk, and one way only where only one party faces it; and
- the places where deals legitimately differ, which are commercial, are the places an order form can vary, and the legal allocation of risk is not variable by an order form at all.

One position is deliberately provider-favorable: the provider may change the agreement and the policies at any time by publishing a new release, without notice beyond the release list. Section 2.2 of this guide explains the one limit on it.

## 2. The Documents and How They Fit Together

The agreement is an assembly. The Master Subscription Agreement (the **MSA**) is the governing document. Seven policies are binding terms it incorporates. One of them, the subprocessor list, is the list the Data Processing Addendum refers to, and it always applies in its current version. Each order form is the record of one purchase, and each product's terms page says what that product is.

| Document | Role | Where it lives |
| --- | --- | --- |
| [Master Subscription Agreement](master-subscription-agreement.md) | Governing terms for every customer | Trust Center, in every release |
| [Security Requirements Document](security-requirements-document.md) | Security program and the split of responsibilities | Trust Center, in every release |
| [Data Processing Addendum](data-processing-addendum.md) (DPA) | Personal-data processing terms | Trust Center, in every release |
| [AI Usage Policy](ai-usage-policy.md) | How AI features and AI tools use and protect data | Trust Center, in every release |
| [Refund Policy](refund-policy.md) | When fees are refunded or credited | Trust Center, in every release |
| [Support Policy](support-policy.md) | Support plans, hours, severities, targets | Trust Center, in every release |
| [API and Usage Policy](api-and-usage-policy.md) | Rules of use, usage limits, fair use, protective limits | Trust Center, in every release |
| [Subprocessors](subprocessors.md) | The subprocessor list the DPA incorporates | Trust Center; the current list always applies |
| Product Terms | What one product is and includes | Trust Center, one page per product, outside the releases |
| Order Form | One customer's purchase | A signed PDF in that customer's own Drive folder |

`system/legal/README.md` is the registry of the documents and their statuses. `system/legal/publications.md` is the log of every release and product terms page published.

### 2.1 Order of precedence

When two of these conflict, MSA Section 2.3 settles it in this order:

1. **The order form**, for what it orders, and for the terms of the MSA only within the Permitted Overrides.
2. **The DPA**, but only on the processing of personal data.
3. **The MSA.**
4. **The other policies.**
5. **The Product Terms.**
6. **The Documentation.**

The order form is the negotiated deal and wins, but its power to vary the MSA is bounded by Section 3.4. The DPA ranks above the MSA on its own subject because privacy law often requires it. Product Terms rank below the legal documents because they describe a product and are changed through the product catalog, without the approval a legal document needs; MSA Section 3.3 says they never vary the MSA or a policy.

### 2.2 Releases, and the one limit on changing them

The MSA and the policies are published together as numbered **releases**. A release is never edited. The current release is at each document's Trust Center address, and every earlier release stays at its own release address.

MSA Section 2.2 lets the provider update the MSA and any policy at any time by publishing a new release. The new release takes effect on its date for every customer. The provider gives no other notice: the release list in the Trust Center is the notice, and the customer is responsible for reading it.

One commitment limits this. For services under an order form signed before a release, the release does not materially reduce the security, data protection, support, or availability commitments the customer had at the start of its current subscription term, and does not add a material new cost or restriction, until that term ends. Everything else can change at once. A release never changes a signed order form's services, fees, quantities, dates, or overrides.

### 2.3 The Agreement Version override

By default an order form names the MSA at its current address, so the current release always governs. A customer that wants fixed terms asks for the **Agreement Version** override (MSA Sections 2.5 and 3.4). The order form then names one release, and that release's MSA and policies govern that form's services while its lines are in force, renewals included. A later order form decides again for its own lines.

The override fixes the MSA and the policies only. It never fixes the Product Terms or the subprocessor list.

### 2.4 Product Terms

Each product in `system/products/` has a public terms page built from its catalog file: its name, description, deliverables, client responsibilities, service limits, and exclusions. MSA Section 3.3 makes that page part of what the customer ordered, and Section 1.24 makes it part of the Specification.

**A product's features, functions, and capabilities are defined only in its Product Terms.** The MSA and the policies state how the provider behaves; they make no claim about what a product does. Do not add a capability claim to a legal document. Put it in the product's catalog file.

The provider may update Product Terms at any time, and the current page always applies, even under the Agreement Version override. Two limits apply: an update never changes what a signed order form states, and it does not materially reduce what the customer ordered during a subscription term in force. Where an order form and the Product Terms differ, the order form controls (Section 3.5). A retired product's page stays published, marked as no longer sold.

### 2.5 Subprocessors

The DPA's subprocessor list is its own document, [`subprocessors.md`](subprocessors.md), so that the list can change without touching the DPA's text. It ships with `None` as its list and stays `Draft`. **Release 1 cannot be published until the operator lists the organization's real subprocessors there, including its hosting provider, and approves it.**

A change to the list is given by publishing the updated list; the customer's ten-business-day objection period under DPA Section 9.6 runs from publication.

## 3. Key Terms

The definitions in MSA Section 1 are the vocabulary of the whole set. The ones that carry the most weight are these.

**Provider and Customer.** Provider is the operating entity in `system/organization.md`, which publishing substitutes for the bracketed placeholders. Customer is the entity that signs an order form.

**Order Form.** The signed document for a purchase. It is the only way to buy and the only way to accept the MSA.

**Subscription Software, Subscription Services, One-Time Services.** The three kinds of thing an order form can buy, which are also the three Contract Categories in the product catalog. Subscription Software is hosted software for a term. Subscription Services are recurring professional services for a term, such as a retainer or managed administration. One-Time Services are professional services with a defined scope and end. The MSA applies its term, renewal, and renewal-pricing rules to the first two and its acceptance, change-order, and convenience-termination rules to the third.

**Specification.** What the customer ordered: the order form line, the services description in the form's Appendix A, and the product's Product Terms.

**Product Terms.** The product's public terms page. See Section 2.4 of this guide.

**Release.** A numbered, dated set of the MSA and the policies, published together and never edited.

**Permitted Overrides.** The closed list in MSA Section 3.4 of sections an order form may vary. See Section 4.3 of this guide.

**Policies.** The seven documents named in MSA Section 1.16, each incorporated and binding.

**Customer Contacts.** Where notices go. The notice contact is the notice email on the customer's most recently signed order form. The customer may give a separate billing, privacy, or security contact in writing; otherwise the notice contact serves.

**Customer Data, Usage Data, Outputs.** Customer Data is what the customer puts into the services or gives the provider's people to do the work, and what is generated from it; the customer owns it. Usage Data is telemetry and de-identified operational data; the provider may use it, but not in a form that identifies the customer.

**Restricted Data.** The categories Section 1.12 of the DPA prohibits by default: health information, payment card data, government identifiers, financial credentials, children's data, and the like. An order form can authorize a category when the Product Terms say the product supports it.

**Deliverables.** Work products of professional services. The customer gets a perpetual license on payment; the provider keeps its reusable technology; an order form can grant ownership of a specific deliverable.

**Trust Center.** The area of the organization's website at `/trust` that holds the current release, every earlier release, the release list, and the Product Terms.

## 4. The Order Form

### 4.1 What it is

An order form is governed by the MSA and varies it only within the Permitted Overrides. `setup-order-form` drafts it from the product catalog, exports it as a PDF to the customer's own Drive folder, and walks the user through Google Docs eSignature. A person sends the signature request; the agent never does. The form binds when both parties have signed, and the later signature date is its effective date. An unsigned form expires on the offer expiry date it states. A signed form is never changed: a change is a new order form of the kind Change Order.

The form's signed PDF is the record. `update-contracted-products` reads it into the customer's `contracted-products.md`, including which release governs it.

### 4.2 What it contains

MSA Section 3.2 lists the contents and Exhibit A sets their order. They are the nine parts of `formats/external/order-form.md`:

| Exhibit A | Part of the order form |
| --- | --- |
| A.1 Title and Summary | Form kind, date, offer expiry |
| A.2 Parties | Provider and customer details, the customer's notice email, signatories |
| A.3 Order Lines | One table per Contract Category, each line linked to its Product Terms |
| A.4 Totals | Totals by currency and frequency |
| A.5 Renewal and Notice | Whether each line renews, and the notice days |
| A.6 Governing Agreement | The MSA's title, release, address, and the acceptance clause |
| A.7 Overrides | Each Permitted Override, or `None` |
| A.8 Signatures | One block per signatory |
| A.9 Appendix A: Services Description | Each product's name, specification, and deliverables on the form date |

The acceptance clause is fixed by the order-form contract and must not be reworded: `By signing this Order Form, Customer accepts the Master Subscription Agreement at <URL>, which governs this Order Form.`

### 4.3 What it may override

An order form may vary **commercial sections only**. MSA Section 3.4 lists them:

- Section 2.5, to make the Agreement Version override.
- Section 3.6, Affiliates, to name the Affiliates that may use the services.
- Section 4.5, Usage Limits.
- Section 4.7, Beta Features, to make a beta feature a supported part of the services.
- Section 5.9, Restricted Data, to authorize a category the product supports.
- Section 5.10, Data Export and Deletion.
- Section 6, Professional Services.
- Section 7, Support, Availability, and Service Levels, including adding an uptime commitment with Service Credits.
- Section 8, Fees, Payment, and Taxes.
- Sections 9.2 to 9.4, Subscription Term, Renewal and Non-Renewal, and One-Time Services.

Everything else, including the allocation of legal risk in Sections 10 through 17, can be changed only by a signed written amendment. An override written against a section outside the list has no effect, and `setup-order-form` refuses to write one.

The line is drawn here because the listed sections differ legitimately from deal to deal, and the person drafting an order form can be trusted to vary them. The others are what the organization's counsel and insurers need to rely on across every customer. Each override applies to that order form only.

## 5. Section-by-Section Walkthrough

**Section 1, Definitions.** Twenty-nine terms. Not overridable.

**Section 2, Structure.** The assembly, releases and the limit on them, precedence, acceptance by signature only, and the Agreement Version override. Only 2.5 is overridable, and only to name a release.

**Section 3, Ordering.** The three kinds of service, order forms, Product Terms, Permitted Overrides, the Specification, Affiliates, and purchase orders. Only 3.6 is overridable. The purchase-order clause (3.7) is provider-protective by necessity: procurement portals attach terms automatically.

**Section 4, Services and Use.** Provision, authorized users, use restrictions, usage limits, changes to the services, beta features, suspension, and third-party services. Balanced points: no charge for use beyond what was ordered unless the order form states a rate (4.5); no material reduction of ordered software mid-term, and sixty days' notice before dropping a feature the Specification describes (4.6); suspension needs notice and a chance to fix except for immediate risk (4.8). 4.5 and 4.7 are overridable.

**Section 5, Customer Data, Privacy, Security, and AI.** The MSA states each obligation and points to the DPA, the Security Requirements Document, and the AI Usage Policy for the detail. The one position it states itself is that the customer owns Customer Data and Outputs. 5.9 and 5.10 are overridable.

**Section 6, Professional Services.** Full mechanics, so order forms stay short: performance standard, fee basis, expenses, change orders, customer cooperation, acceptance of deliverables, ownership, personnel, and subscription services. Overridable in full.

**Section 7, Support, Availability, and Service Levels.** The MSA commits to the Support Policy and to commercially reasonable availability. An uptime percentage and service credits exist only when an order form adds them. Overridable.

**Section 8, Fees, Payment, and Taxes.** Fixed defaults; see Section 7 of this guide. Overridable in full.

**Section 9, Term, Renewal, and Termination.** Twelve-month terms and twelve-month renewals unless the order form says otherwise; thirty days' notice of non-renewal; convenience exit from one-time services; termination for uncured breach and insolvency; the effect of termination. 9.2 to 9.4 are overridable.

**Sections 10 to 18.** Ownership, confidentiality, warranties, indemnification, limitation of liability, compliance, publicity, governing law and disputes, and general terms. None is overridable. Notices (18.2) go by email to the notice contact, with a legal notice also sent by courier to the address on the order form.

**Exhibit A, Order Form Contents.** The nine parts of the order form.

## 6. Placeholders the Operator Fills In

Publishing substitutes the organization's details for the bracketed placeholders. The whole set uses nine, and each is a field of `system/organization.md`. Nothing about a customer is ever a placeholder.

| Placeholder | What goes there |
| --- | --- |
| `[Operating Entity Name]` | The legal name of the operating entity |
| `[Operating Entity Type]`, `[Formation Jurisdiction]` | Entity type and place of formation, as in "a Delaware corporation" |
| `[Public Domain]` | The organization's public website host; the Trust Center is at `/trust` on it |
| `[Legal Email]` | Legal notices, privacy matters, and countersignature requests |
| `[Support Email]` | Support requests and escalations |
| `[Security Email]` | Security and vulnerability reports |
| `[Billing Email]` | Billing questions, disputes, refunds, and chargebacks |
| `[Support Time Zone]` | The support time zone in the Support Policy |

Everything else is fixed text, including every commercial number, the governing law, and the arbitration seat. An organization that needs a different choice changes the text through `update-legal-documents`. The hosting provider is not named anywhere in the set; it appears only as a row of the subprocessor list.

## 7. Defaults and Why They Were Chosen

The operator settled these defaults on 2026-12-10.

| Term | Default | Favors | Why |
| --- | --- | --- | --- |
| Changing the terms | By publishing a release, in force on release, no other notice | Provider | The provider can keep one set of terms for every customer. The limit in MSA Section 2.2 keeps the commitments a customer bought for its current term. |
| Fixed terms | Only by the Agreement Version override on an order form | Neutral | A customer that needs fixed terms can have them, deal by deal. |
| Product Terms | Updated at any time; never fixed; the same limit as a release, and no material reduction of what was ordered mid-term | Provider | Products change faster than contracts. The order form's own statements never change. |
| When an order form binds | When both parties have signed; effective on the later signature date | Neutral | Matches the two signature blocks on the form. |
| Payment terms | Net 30 from invoice date | Neutral | Market standard. |
| Invoicing when the form says only a frequency | Recurring lines in advance at that frequency, no more often than monthly; one-time lines on completion | Neutral | Each order line carries its own frequency. |
| Use beyond what was ordered | Not billed unless the order form states a rate | Customer | No surprise charges; more use is a further order form. |
| Late interest | 1% per month or the legal maximum | Slightly customer | Deters late payment without being punitive; none runs on disputed or wrongly invoiced amounts. |
| Invoice dispute window | 30 days, with 30 days to resolve | Neutral | Long enough for accounts payable; short enough that disputes do not surface a year later. |
| Suspension for non-payment | 15 days overdue, then 10 business days' notice | Customer | A provider should not switch off a business for one late invoice. |
| Cure period for material breach | 30 days, with a 10-day fast path for each side's gravest breach | Neutral | Standard, and the fast paths are symmetrical. |
| Initial term when no end date is stated | 12 months | Neutral | One year everywhere unless the order form says otherwise. |
| Renewal term | 12 months | Neutral | The same rule. An order form can state a different period or no renewal. |
| Non-renewal notice | 30 days, either party | Neutral | Long enough to plan, short enough that a customer is not trapped by a missed window. |
| Renewal pricing | List price, uplift capped at the greater of 5% and CPI-U inflation plus 3 points, 45 days' notice | Neutral | The provider can move with the market; the customer has a ceiling and time to decide. |
| Post-term export and deletion | 60-day export period, deletion within 30 days after | Neutral | Stated once, in DPA Section 14; the MSA points to it. |
| Security incident notice | Within 72 hours of confirmation | Customer | Stated identically in the DPA and the Security Requirements Document. |
| Scheduled maintenance notice | At least 48 hours | Neutral | In the Support Policy. |
| Subprocessor changes | Notice by publishing the list; 10 business days to object | Provider | Consistent with releases. Raise it with counsel (Section 10). |
| Deliverable acceptance | 10 business days, then deemed accepted | Neutral | A real review period without open-ended acceptance. |
| Deliverable warranty | 30 days after acceptance | Slightly customer | Catches what acceptance testing missed. |
| Feature discontinuation notice | 60 days plus a migration path | Customer | The provider can evolve the product; the customer is not surprised mid-term. |
| One-time services convenience exit | 15 days' notice, paying for work done | Customer | The customer is never locked into a project. |
| Confidentiality tail | 5 years; data and trade secrets longer | Neutral | Standard. |
| Liability cap | 12 months' fees, mutual | Neutral | The most common B2B cap and the one insurers price. |
| Enhanced cap | 2x, mutual | Neutral | A higher cap for security and data-protection breaches, mirrored by one for the customer's misuse. |
| Uncapped | Indemnities, confidentiality, fees owed, fraud, gross negligence, willful misconduct | Neutral | Each applies to both sides. |
| IP indemnity | Worldwide, from the provider | Customer | A customer is covered wherever it uses the services. |
| Customer indemnity | Customer Data and breach of use restrictions or law only | Customer | Not the customer's whole business. |
| Publicity | Opt-out, withdrawable at any time | Neutral | The provider can build a customer list; the customer can leave it with one email. |
| Governing law | Delaware, as fixed text | Neutral | A well-developed commercial law both sides' counsel know. |
| Disputes | Executive escalation, then AAA arbitration in Wilmington, fees shared | Neutral | Confidential and faster than court; escalation resolves most disputes first. |
| Withholding tax | No gross-up; cooperation to minimize | Customer | The customer does not pay the provider's tax. |

## 8. How the Agreement Meets This Application

Every legal event has a record in this repository or in the customer's own Drive folder.

- **Changing a document.** `update-legal-documents` is the only skill that edits a document. An edit returns the document to `Draft`, and only the operator's explicit word sets it to `Approved`.
- **Publishing.** `update-legal-documents` in `publish` mode builds a new numbered release when a published document, the registry, or `system/organization.md` changed, after the operator's explicit yes. It refuses while any published document is `Draft` or an organization value a document needs is `None`. It logs each release in `system/legal/publications.md`.
- **Product Terms.** `update-product` changes a product's catalog file. The same publish run refreshes the product's terms page.
- **Order forms.** `setup-order-form` drafts the form, names the MSA and its release, carries the acceptance clause, applies the price gate, and limits overrides to MSA Section 3.4. It refuses to draft while no release is published.
- **What a customer contracted.** `update-contracted-products` records each signed form's lines and the release that governs them (`Release N`, or `Release N Pinned` under the Agreement Version override).
- **Renewals.** `report-client-status` flags lines whose non-renewal notice deadline is near, from the end date and notice days recorded for each line.

Nothing in the application yet tells customers that a new release was published. The MSA does not promise it.

## 9. Negotiating with the Set

Most customer asks have a home in the Permitted Overrides, so the person drafting the order form can meet them without counsel:

| Customer ask | Where it goes |
| --- | --- |
| Terms that do not change during the deal | The Agreement Version override (Section 2.5) |
| Net 45 or Net 60, or a different invoicing schedule | Override of Section 8.2 |
| Price held flat at renewal, or a lower cap | Override of Section 8.7 |
| No automatic renewal, or a shorter renewal period | The form's Renewal and Notice part; Section 9.3 provides for it |
| 60 or 90 days' non-renewal notice | The form's notice days; Section 9.3 |
| Uptime commitment with Service Credits | Override of Section 7.3, stating the percentage, measurement, credit schedule, and claim period |
| A higher support plan | Named on the order form; Section 7.1 picks it up |
| A stated export period, or export assistance included | Override of Section 5.10 |
| Affiliates using the services | Override of Section 3.6, naming them |
| Health or payment card data | Override of Section 5.9, only where the Product Terms say the product supports it |
| Ownership of a custom deliverable | Override of Section 6.7 for that deliverable |
| A rate for use beyond the ordered quantity | Override of Section 4.5 |

Asks that reach past the list, such as a higher liability cap, a different governing law, notice of every release, or an on-site audit beyond Section 13 of the DPA, are amendments: a separate document signed by someone with authority to accept the risk.

## 10. Before You Approve and Publish

`Approved` records the operator's decision. It is not counsel review.

**Statements of fact to confirm.** The set no longer claims any product capability, but it still states how the provider operates. Confirm each of these is true of the organization before approving the document that states it, or change the text:

- encryption in transit with TLS 1.2 or higher and at rest with AES-256 or an equivalent (Security Requirements Document 13.1; DPA Annex II);
- multi-factor authentication for the organization's own administrative, support, and production access (Security Requirements Document 9.3);
- tenant isolation and its testing (Security Requirements Document 10);
- security logs kept for at least one year (Security Requirements Document 13.3; DPA Annex II);
- backups, tested recovery, and business continuity (Security Requirements Document 14);
- incident notice within 72 hours of confirmation (Security Requirements Document 17; DPA 8.1);
- 48 hours' notice of scheduled maintenance (Support Policy 18);
- support hours, plans, and response targets (Support Policy 4, 5, and 7);
- a 60-day export period and deletion within 30 days after it (DPA 14);
- the categories of data subjects and personal data in DPA Annex I;
- the subprocessor list, which must be filled in before release 1.

**Points to raise with counsel.**

- The provider may change the MSA and the policies without individual notice (MSA 2.2). Some jurisdictions limit how far a party may change a contract unilaterally.
- Subprocessor changes are notified by publishing the list (DPA 9.5). Counsel should confirm this meets the notice requirements of the privacy laws that apply to the organization's customers.
- The governing law, arbitration seat, and CPI-U index are United States choices.
- The DPA's transfer terms name Irish law and courts for the EU clauses.

## 11. Maintaining the Set

Change a document only through `update-legal-documents`, then publish a new release. A release never edits a published one.

- When a change moves a section number, check every cross-reference in the set, in Exhibit A, and in this guide. The documents cite each other by section number, and order form overrides cite MSA sections by number.
- `setup-order-form` and `formats/external/order-form.md` rely on MSA Section 3.4 being the list of Permitted Overrides. If that number ever moves, change them in the same change.
- When a change adds or removes a Permitted Override, update MSA Section 3.4, Exhibit A.7, and Section 4.3 of this guide together.
- When the order-form contract changes, update MSA Section 3.2, Exhibit A, and Section 4.2 of this guide.
- Never add a product capability to a legal document. It belongs in the product's catalog file.
- Run `python3 scripts/check.py` after every edit. It checks placeholders, Trust Center addresses, and links.
