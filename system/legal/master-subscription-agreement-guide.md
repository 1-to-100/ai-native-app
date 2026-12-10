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

This guide explains the Master Subscription Agreement template in [`master-subscription-agreement.md`](master-subscription-agreement.md): what it is for, how it fits with the other documents in this directory and with the product, the key terms it defines, and why each default lands where it does. It is written for the operator who publishes the agreement through Trust Center, the Customer Success person who drafts order forms against it, and the customer's counsel who reads it. It is not legal advice. Have counsel admitted in the governing jurisdiction review the generated agreement before it is published.

## 1. Purpose and Drafting Philosophy

The agreement is the one contract every customer of a Baseplate application accepts. A self-serve customer accepts it at the entry hold before using the product; a contract customer accepts it by signing an order form. There is one agreement for both, and it is published in numbered versions that are never edited.

The template was drafted to be **balanced**. A vendor-form subscription agreement is usually written to shift risk onto the customer: one-sided indemnities, a liability cap with carve-outs that run only one way, suspension at will, refunds at discretion, and policies the vendor can change at any time. Those terms do not survive contact with a competent procurement team, so every enterprise deal starts with a long redline, and the vendor ends up negotiating its own paper down to something reasonable anyway. This template starts at reasonable. The intent is that:

- a customer's counsel can read it and find the protections they would otherwise have to ask for, so most deals sign without a redline;
- the provider keeps what it needs to run a multi-tenant service: ownership of its technology, the right to update the product and its policies, usage limits, suspension for real risk, and a liability cap it can insure;
- every obligation runs both ways where both parties face the same risk, and runs one way only where only one party faces it; and
- the places where deals legitimately differ, which are commercial, are the places an order form can vary, and the places where they should not differ, which are legal allocation of risk, are not variable by an order form at all.

Where the template chooses a number or a position, Section 7 of this guide says what it is, which side it favors, and why it was chosen.

## 2. The Documents and How They Fit Together

The agreement is an assembly. The Master Subscription Agreement (the **MSA**) is the governing document; the six policies published in the Trust Center are secondary binding terms incorporated by reference; and each order form or online order is the record of a particular purchase.

| Document | Role | Who produces it | Where it lives |
| --- | --- | --- | --- |
| Master Subscription Agreement | Governing terms for every customer | Trust Center generates it from this template | Trust Center, numbered versions |
| Security Requirements Document | Security program, responsibility split | Trust Center, from `security-requirements.md` | Trust Center |
| Data Processing Addendum (DPA) | Personal-data processing terms | Trust Center, from `data-protection-addendum.md` | Trust Center |
| AI Usage Policy | How AI features use and protect data | Trust Center, from `ai-usage-policy.md` | Trust Center |
| Refund Policy | When fees are refunded or credited | Trust Center, from `refund-policy.md` | Trust Center |
| Support Policy | Support plans, hours, severities, targets | Trust Center, from `support-policy.md` | Trust Center |
| API and Usage Policy | AI Credit metering, allotments and top-ups, exhaustion, fair use, protective limits | Trust Center, from `api-and-usage-policy.md` | Trust Center |
| Order Form | A contract customer's purchase, amending one MSA version | Operator drafts and issues; Customer Administrator signs | Order Forms module |
| Online Order | A self-serve purchase at list terms | Customer, within the product | Subscriptions module |
| Documentation | Describes what the software does | Provider | In the product and the Trust Center |

### 2.1 Order of precedence

When two of these conflict, MSA Section 2.3 settles it in this order:

1. **The order form**, but only for the services it orders and only within the Permitted Overrides.
2. **The DPA**, but only on the processing of personal data.
3. **The MSA.**
4. **The other five policies.**
5. **The Documentation** and the terms shown for an online order at purchase.

The reasoning: the order form is the negotiated deal and should win, but it cannot be allowed to vary everything, so its precedence is bounded by Section 3.4. The DPA ranks above the MSA on its own subject because privacy law often requires it, and the DPA itself only claims to control on personal-data processing. The policies rank below the MSA because the provider can update them without a signature, and a document that can be changed unilaterally must not be able to override one that cannot. Each lower document supplements the higher ones; it never reduces them.

### 2.2 Policy versions and term protection

The policies are republished independently by Trust Center, while an order form pins one exact MSA version. MSA Section 2.2 resolves the tension: the version of a policy that applies is the one currently published, but during a paid subscription term the provider may not materially reduce the security, data protection, support, or availability commitments the customer started the term with, may not impose a material new cost or restriction, and must notify Customer Administrators of material changes. If a change would reduce a commitment, the old commitment carries the customer to the end of the term.

Trust Center also lets a System Administrator make a policy Unpublished, which takes it off the Trust Center listing, the public footer, and its address; only the MSA itself is always Published. Section 2.2 keeps that from silently dropping a binding term: making a policy Unpublished changes nothing on its own, and the version last published before it was made Unpublished stays incorporated until the provider either publishes a new version of that policy or withdraws it by notice to Customer Administrators. A withdrawal is a policy change like any other, so it carries the same notice and the same term protection, and while a policy is Unpublished the provider makes its last version available to the customer on request (Trust Center also keeps each of its versions readable to a System Administrator and to anyone whose own acceptance, or whose customer's customer-wide acceptance, names that version).

This is the balanced middle between pinning every policy version into every order form, which the product does not do and which would freeze security improvements, and letting the provider change the deal at will. The provider keeps the ability to raise its standards for everyone at once; the customer keeps the floor it bought.

### 2.3 Versions of the MSA

Trust Center publishes each generation of the MSA as a numbered, immutable version. An order form names the version it amends and never moves to a newer one. MSA Section 2.5 states the consequence: a new version governs online orders and order forms made after it is published, and governs an existing order form's services from the start of their next renewal term. In the meantime the pinned version, as varied by the order form, continues to govern that order form's services for the current term.

Trust Center holds every user at entry until the current version is accepted, including users of a customer with a current executed order form, because the catalog retired any exemption. Section 2.5 makes that acceptance safe for both sides: it is a condition of access, it binds the customer to the new version for new purchases, and it does not alter the executed order form's terms for its current term.

## 3. Key Terms

The definitions in MSA Section 1 are the vocabulary of the whole contract set. The ones that carry the most weight are these.

**Provider and Customer.** Provider is the operating entity named in the application's own identity, which Trust Center substitutes for the bracketed placeholders at generation. Customer is the entity that accepts the agreement; the template uses "Customer" throughout rather than "you" because the counterparty is always a business.

**Order, Order Form, Online Order.** An Order is either kind of purchase. An **Order Form** is the signed document for a contract sale, issued by the operator and signed by a Customer Administrator inside the product. An **Online Order** is a self-serve purchase at the prices and terms shown in the product, paid by card through the payment processor. Both are governed by the same MSA; only an Order Form can vary it.

**Subscription Software, Subscription Services, One-Time Services.** The three kinds of thing an order form can buy. Subscription Software is the hosted product, for a term. Subscription Services are recurring professional services for a term, such as managed administration or a retained block of hours. One-Time Services are professional services with a defined scope and end, such as implementation or migration. The MSA applies its subscription, renewal, and renewal-pricing rules to the first two and its acceptance, change-order, and convenience-termination rules to the third. In the Order Forms module, Subscription Software is a subscription line against the catalog; both kinds of service are service lines, and a recurring service records its interval and period in the line's notes, since the module has no recurring service line type.

**Specification.** What the order form says each item is. For software it is the package, quantity, and limits on the line, read with the Documentation. For services it is the scope, deliverables, assumptions, milestones, and acceptance criteria on the line, and it is complete: anything not on the order form is out of scope until a change order adds it. This is how the order form carries the detailed description of the delivered product without the MSA having to anticipate it.

**Permitted Overrides.** The closed list in MSA Section 3.4 of sections an order form may vary. See Section 4.3 of this guide.

**Policies.** The six Trust Center documents named in MSA Section 1.18, each incorporated and binding.

**Customer Data, Usage Data, Outputs.** Customer Data is what the customer puts in and what the product generates from it, including AI Outputs; the customer owns it. Usage Data is telemetry and de-identified operational data; the provider may use it, but not in a form that identifies the customer. Outputs are owned by the customer as part of Customer Data, which matches the AI Usage Policy.

**Restricted Data.** The categories Section 1.12 of the DPA prohibits by default, which the AI Usage Policy and the Security Requirements Document adopt by reference: health information, payment card data, government identifiers, financial credentials, children's data. An order form can authorize a category when the product supports it.

**Deliverables.** Work products of professional services. The customer gets a perpetual license to use and modify them on payment; the provider keeps its reusable technology; an order form can grant outright ownership of a specific deliverable.

**Customer Administrator.** The role in the product that can accept the agreement for the whole customer and sign order forms. The MSA ties legal authority to that role so that the product's record of who accepted, and who signed, is also the contractual record.

**Trust Center.** Where every version of the MSA and of every Published policy is published, and where acceptance records live. A policy made Unpublished leaves the listing; Section 2.2 says what governs until it returns or is withdrawn.

## 4. The Order Form

### 4.1 What it is

An order form is an amendment to one version of the MSA, limited to the services it orders. The operator drafts it, issues it, and the issue fixes the MSA version, locks the form, and records the operator's signatory. A Customer Administrator signs it inside the product by confirming their name and title and consenting to sign electronically, or the parties execute it independently of the product as a document signed by an authorized representative of each side, which the operator then records in the product, attaching the signed copy and entering the customer signatory's name, title, and signing date, against the same MSA version. Either way that signature executes the form and records the customer's acceptance of the MSA version it names. From that moment the form is immutable; a change is a new order form, and the only thing ever written to an executed form is a recorded non-renewal. The product gives a printable copy before and after signature.

These rules are stated in MSA Section 3.2 and mirrored, as constraints, in the Order Forms PRD at `../0020-order-forms.md`. The MSA states the legal effect; the PRD states the product behavior; neither contradicts the other.

### 4.2 What it contains

MSA Section 3.2 lists the contents and Exhibit A sets their order on the printed form. The list corresponds one-to-one with the data the Order Forms module records:

| Order form content | Order Forms module field or object |
| --- | --- |
| Order Form number, and any earlier Order Form it follows | Order Number, Follows |
| MSA version amended | Master Agreement Version |
| Customer and notice contact (legal name and registered address are those recorded in Customer Representatives) | Customer (display name), Notice Contact |
| Start date and initial term | Start Date, Term |
| Subscription Software lines | Order Form Subscription Lines: Subscription, Quantity, Unit Price, Billing Interval, Notes |
| Subscription Services and One-Time Services lines, with Specification | Order Form Service Lines: Description, Fee, Invoiced, Notes |
| Billing method, purchase order number | Billing Method, Purchase Order Number |
| Invoice timing, invoice frequency, payment terms in days | Invoice Timing, Invoice Frequency, Payment Terms |
| Automatic renewal on or off | Auto-Renewal |
| Permitted Overrides | Order Form Term Overrides: Agreement Section (from Permitted Override Sections), Replacement Text |
| Signatories | Issuer Name and Title, Issued At, Signer Name and Title, Signing Date, and, for a jointly executed form, Signed Copy |

Named Affiliates are recorded only as an override of Section 3.6, an Order Form Term Overrides row, and print under Exhibit A.5; neither a line's Notes nor a commercial term names them.

### 4.3 What it may override

The interview that produced this template settled that an order form may vary **commercial sections only**. MSA Section 3.4 lists them:

- Section 3.6, Affiliates, to name the Affiliates that may use the services.
- Section 4.5, Usage Limits, to state the limits for this deal.
- Section 4.7, Beta Features, to make a beta feature a supported part of the services.
- Section 5.9, Restricted Data, to authorize a category the product supports.
- Section 5.10, Data Export and Deletion, to state an export period for this deal or include assistance.
- Section 6, Professional Services, for fee basis, expenses, acceptance, personnel, and deliverable ownership.
- Section 7, Support, Availability, and Service Levels, including adding an uptime commitment with Service Credits.
- Section 8, Fees, Payment, and Taxes, for payment terms, invoicing schedule, renewal price cap, and the like.
- Sections 9.2 to 9.4, Subscription Term, Renewal and Non-Renewal, and One-Time Services.

Everything else, which is the allocation of legal risk in Sections 10 through 17 and the structural sections 2 and 3, can be changed only by a signed written amendment. An amendment can be attached to an order form, but it is a different instrument, signed by an authorized representative of each party, not a line in the overrides table. An override written against a section outside the list has no effect.

Why the line is drawn here: the sections in the list are the ones that differ legitimately from deal to deal, and a Customer Success person can be trusted to vary them. The sections outside the list are the ones a company's counsel and insurers need to be able to rely on across the whole customer base. Letting a sales motion vary the liability cap or the indemnity in a free-text field would turn every deal into a bespoke risk position no one is tracking. The Order Forms module offers only these sections when an operator adds an override, from a list a System Administrator maintains for a deployment whose template differs, and the printed form states that no other section is varied.

Overrides are scoped three ways: to that order form only, to the services ordered on it only, and never to the MSA generally or to another order form. An expansion order form for the same customer must restate any override it needs.

### 4.4 What an online order is

A self-serve purchase inside the product, through the Subscriptions module and the payment processor. MSA Section 3.3 gives it a twelve-month term that renews automatically, cancellation at period end from within the product, and no overrides at all. The pricing page's fine print, which the Subscriptions PRD seeds, says the same thing in plainer words. A customer that needs anything different moves to an order form.

## 5. Section-by-Section Walkthrough

Each entry says what the section does, how it is balanced, and whether an order form can touch it.

**Section 1, Definitions.** Thirty terms, alphabetical; Customer Administrator and Customer Representative share Section 1.5. Not overridable, though an order form's Specification fills in what the defined terms refer to for that deal.

**Section 2, Structure.** The assembly, policy incorporation with term protection, precedence, acceptance, and versions. Not overridable. Acceptance (2.4) names the three ways a customer becomes bound and ties each to a product record.

**Section 3, Ordering.** The three order types, order forms, online orders, permitted overrides, specification, affiliates, and purchase orders. Only 3.6 is overridable. The purchase-order clause (3.7) is vendor-protective by necessity: procurement portals attach terms automatically, and no provider can accept a different contract with each invoice.

**Section 4, Services and Use.** Provision, authorized users, use restrictions, usage limits, product changes, beta features, suspension, and third-party services. Balanced points: use restrictions carry the reverse-engineering exception that law requires; usage overages get a conversation before throttling (4.5); the provider may not materially reduce ordered functionality mid-term and must give sixty days' notice and a migration path before dropping a described feature (4.6); beta features are excluded from support and warranty but not from data protection (4.7); suspension requires notice and an opportunity to fix except for immediate risk, must be as narrow as possible, must be lifted promptly, and is not billed when it is not the customer's fault (4.8). 4.5 and 4.7 are overridable.

**Section 5, Customer Data, Privacy, Security, and AI.** The interview chose **reference only** for data commitments: the MSA states the obligation and points to the DPA, Security Requirements Document, and AI Usage Policy for the detail, timing, and mechanics. That keeps one source of truth per topic and lets those policies improve without an MSA republication. The one position the MSA does state itself is structural: the customer owns Customer Data and Outputs. Even the post-term export period and deletion schedule (5.10) are read from the DPA and the Security Requirements Document, so the MSA never has to be republished when those policies change. 5.9 and 5.10 are overridable.

**Section 6, Professional Services.** Full mechanics, so order forms stay short: performance standard, fee basis with estimate protection, pre-approved expenses at cost, written change orders with no charge for provider-caused changes, customer cooperation with schedule relief, deliverable acceptance with a ten-business-day review and deemed acceptance, deliverable ownership, personnel, and subscription services. Overridable in full, because services deals vary more than software deals.

**Section 7, Support, Availability, and Service Levels.** The interview chose to leave every aspect of availability and support to the policies. The MSA commits to the Support Policy, to commercially reasonable availability, and to the maintenance and incident communication the Support Policy and Security Requirements Document describe. An uptime percentage and service credits exist only when an order form adds them, and the Refund Policy then governs the credits, as it already assumes. Overridable, which is how an enterprise SLA is added.

**Section 8, Fees, Payment, and Taxes.** Fixed defaults rather than placeholders; see the table in Section 7 of this guide. Balanced points: no interest on amounts the provider agreed to correct or invoiced wrongly (8.3); a thirty-day dispute window with no suspension and no interest while a good-faith dispute is being resolved (8.4); refunds where the MSA says so and the Refund Policy otherwise (8.5); fifteen days overdue plus ten business days' notice before suspension (8.6); renewal at list price with a capped uplift and forty-five days' notice of a different price (8.7); no gross-up on withholding, which is the customer-favorable position, balanced by cooperation to minimize withholding (8.8). Overridable in full.

**Section 9, Term, Renewal, and Termination.** Twelve-month terms that renew in twelve-month renewal terms, matching the Order Forms module's renewal automation; thirty days' notice of non-renewal by either party; cancellation in-product for online orders; convenience termination of one-time services on fifteen days' notice paying for work done; termination for uncured material breach after thirty days, with a ten-day fast path for each side's most serious breach; insolvency; effect of termination with refunds on provider breach and acceleration on customer breach, less what the provider saves. 9.2 to 9.4 are overridable; 9.5 onward are not.

**Section 10, Ownership.** The provider owns its technology; the customer owns its data, outputs, and materials; feedback may be used but confers no right in the customer's data or confidential information. Not overridable.

**Section 11, Confidentiality.** Mutual, with the order form's terms confidential to both sides, a five-year tail, longer for data and trade secrets, and equitable relief for either party. Not overridable.

**Section 12, Warranties.** Mutual authority; provider warrants conformance to specification and documentation, professional performance with a thirty-day deliverable warranty, no malicious code, and legal compliance; the remedy is fix-or-refund within thirty days; the customer warrants its data and use; a mutual disclaimer. Not overridable.

**Section 13, Indemnification.** Mutual and symmetrical in form. The provider indemnifies for worldwide intellectual property infringement by the services, with the standard exclusions and a procure-modify-replace-or-refund remedy. The customer indemnifies only for Customer Data and for use in breach of the use restrictions or the law, not for its general business operations, and not where the provider caused the problem. Either party may participate in its own defense. Not overridable.

**Section 14, Limitation of Liability.** The structure the interview chose: mutual exclusion of consequential damages, with indemnity payments and data restoration costs expressly direct; a mutual general cap of twelve months' fees under the affected orders; a mutual enhanced cap of two times that amount covering the provider's security and data-protection breaches on one side and the customer's use-restriction and restricted-data breaches on the other; and exclusions from both caps for indemnities, confidentiality breaches, fees owed, fraud, gross negligence, and willful misconduct. Not overridable; a different cap is an amendment.

**Section 15, Compliance.** Mutual legal compliance, export and sanctions, anti-corruption, and government customers. Not overridable.

**Section 16, Publicity.** Name-and-logo use in customer lists on an opt-out that the customer may exercise at any time and the provider honors within thirty days; anything more needs consent. Not overridable.

**Section 17, Governing Law and Dispute Resolution.** Delaware law, as the interview chose. Before arbitration, written notice and commercially reasonable efforts to resolve, escalating to executives within fifteen days and allowing forty-five days in all. Then binding arbitration before a single experienced arbitrator under the American Arbitration Association's Commercial Rules, seated in Wilmington, confidential, with fees shared and each side bearing its own counsel unless a claim was frivolous. Court remains available to either party for injunctive relief protecting intellectual property, confidential information, or data, and to the provider to collect fees more than ninety days overdue. Class and jury waivers. Not overridable.

**Section 18, General.** Notices by email, to the customer's Notice Representatives designated in the product, falling back to the notice contact on the customer's most recently executed order form and then the Customer Administrators, a Notice Representative who is no longer an active or invited user counting as not designated, and to the legal notice email on the provider's side, with a serious notice to the customer also sent by courier to its registered address recorded in the product, where one is recorded; mutual assignment rules with a merger exception and a competitor veto on each side; force majeure with a thirty-day exit for the customer; subcontractors; severability; waiver; amendment; entire agreement without excluding fraud; third-party beneficiaries; interpretation with an express no-contra-proferentem clause; counterparts and electronic signature. Not overridable.

**Exhibit A, Order Form Contents.** The layout of the printed order form, section by section, aligned to the Order Forms module's print surface.

## 6. Placeholders the Operator Fills In

Trust Center generates each published document from its template by substituting the deployment's own details for the bracketed placeholders. The whole set uses one vocabulary of nine, defined in the Supported Placeholders section of `baseplate-kernel-modules/0120-contracts/README.md`, and every placeholder names the Application Information field it is filled from. Every placeholder describes the operating entity; nothing about a customer is ever a placeholder.

| Placeholder | What goes there | Application Information field |
| --- | --- | --- |
| `[Operating Entity Name]` | The legal name of the operating entity, used in every title and wherever a document names the provider | Operating Entity Name |
| `[Operating Entity Type]`, `[Formation Jurisdiction]` | Entity type and place of formation, as in "a Delaware corporation" | Operating Entity Type, Formation Jurisdiction |
| `[Public Domain]` | The product's public domain; `https://[Public Domain]/trust` is the Trust Center, each policy lives at that address plus its slug, and `https://[Public Domain]/trust/subprocessors` is the subprocessor page | Public Domain |
| `[Legal Email]` | Legal notices to the provider, privacy matters, and countersignature requests | Legal Email |
| `[Support Email]` | Support requests and escalations | Support Email |
| `[Security Email]` | Security and vulnerability reports | Security Email |
| `[Billing Email]` | Billing questions, disputes, refunds, and chargebacks | Billing Email |
| `[Support Time Zone]` | The support time zone in the Support Policy | Support Time Zone |

The hosting platform (Vercel) and the subprocessor list in Annex III of the Data Processing Addendum are fixed text; a deployment that hosts elsewhere or uses other subprocessors edits its template. The customer side is generic: the agreement and the policies say "Customer", and the Data Processing Addendum's Annex I and every notice clause point at the customer's legal name, registered address, and Customer Representatives — Notice, Billing, Privacy, and Security — as recorded in the product, which the Customer Representatives module of this catalog maintains.

No template carries a version number or effective date in its body. Trust Center publishes every document as a numbered, dated version, and each policy opens by pointing at its Trust Center address, where that version and date are shown. Every commercial number and every legal choice is fixed text.

## 7. Defaults and Why They Were Chosen

| Term | Default | Favors | Why |
| --- | --- | --- | --- |
| Payment terms | Net 30 from invoice date | Neutral | Market standard; the Order Forms module records payment terms as a number of days, defaulting new forms to 30, and the MSA applies 30 when a form states nothing. |
| Late interest | 1% per month or the legal maximum | Slightly customer | Common vendor paper says 1.5%; 1% deters late payment without being punitive, and no interest runs on disputed or wrongly invoiced amounts. |
| Invoice dispute window | 30 days, with 30 days to resolve | Neutral | Long enough for accounts payable to review; short enough that disputes do not surface a year later. No suspension or interest during a good-faith dispute. |
| Suspension for non-payment | 15 days overdue, then 10 business days' notice | Customer | A provider should not switch off a business for a late invoice; this gives roughly six weeks and a written warning. |
| Cure period for material breach | 30 days, with a 10-day fast path for each side's gravest breach | Neutral | Standard; the fast paths are symmetrical: use-restriction breach for the provider, continuing data-security breach for the customer. |
| Subscription term and renewal | 12 months, renewing in 12-month terms | Neutral | Matches the Subscriptions module's annual plans and the Order Forms module's renewal automation. |
| Non-renewal notice | 30 days, either party | Neutral | Chosen in the interview over 60 or 90 days; long enough to plan, short enough that a customer is not trapped by a missed window. |
| Renewal pricing | List price, uplift capped at the greater of 5% and CPI-U inflation plus 3 points, 45 days' notice | Neutral | The provider can move prices with the market and is protected in a high-inflation year; the customer has a ceiling it can budget to and time to decide. |
| Post-term export and deletion | As the DPA states: 60-day export period, deletion within 30 days after it | Neutral | Reference only in the MSA, by decision: one source of truth per data topic, and the DPA can change without an MSA republication. The DPA's Section 14 holds the number, the Security Requirements Document defers to it, and an order form can state a different period for a particular deal. |
| Security incident notice | Within 72 hours of confirmation | Customer | Stated identically in the DPA and the Security Requirements Document, which the MSA points to for the timing; 72 hours is the GDPR regulator deadline and what enterprise questionnaires ask for. |
| Scheduled maintenance notice | At least 48 hours, in the Support Policy | Neutral | The MSA delegates the window to the Support Policy; 48 hours is enough for a customer to plan and short enough to keep the provider agile. |
| Deliverable acceptance | 10 business days, then deemed accepted | Neutral | Prevents open-ended acceptance; the customer gets a real review period and a correction cycle. |
| Deliverable warranty | 30 days after acceptance | Slightly customer | Vendor paper often gives none; 30 days catches what acceptance testing missed. |
| Feature discontinuation notice | 60 days plus a migration path | Customer | The provider keeps the right to evolve the product; the customer is never surprised mid-term. |
| Confidentiality tail | 5 years; data and trade secrets longer | Neutral | Standard; the longer tails are what privacy and trade-secret law require anyway. |
| Liability cap | 12 months' fees, mutual | Neutral | The most common B2B SaaS cap and the one insurers price. Mutual because both sides can cause harm. |
| Enhanced cap | 2x, mutual | Neutral | Data breaches are the harm customers fear most; a higher cap on them is now expected. It is mirrored by a higher cap on the customer's misuse, which is the harm the provider fears most. |
| Uncapped | Indemnities, confidentiality, fees owed, fraud, gross negligence, willful misconduct | Neutral | Each applies to both sides, and none is a risk a cap should protect. |
| IP indemnity | Worldwide, from the provider | Customer | The previous draft covered United States rights only; a customer anywhere should be covered where it uses the product. |
| Customer indemnity | Customer Data and breach of use restrictions or law only | Customer | The previous draft also covered the customer's whole business operations, which is unrelated to the services. |
| Publicity | Opt-out, withdrawable at any time | Neutral | The provider can build a customer list without chasing consents; the customer can leave it with one email. |
| Governing law | Delaware | Neutral | Chosen in the interview; a well-developed commercial law both sides' counsel know. |
| Disputes | Executive escalation, then AAA arbitration in Wilmington, fees shared | Neutral | Chosen in the interview; arbitration is confidential and faster than court, and the escalation step resolves most disputes before anyone files. Each side bears its own counsel so that neither is deterred from a legitimate claim. |
| Withholding tax | No gross-up; cooperation to minimize | Customer | Gross-up clauses make the customer pay the provider's tax; cooperation gets the provider most of the benefit without that. |

## 8. How the Agreement Meets the Product

The template is written so that every legal event has a product record and every product record has a legal meaning.

- **Publishing.** Trust Center generates the agreement from this template, substituting the deployment's identity, and publishes it as an immutable version. The template's header marks it as requiring acceptance, and the Trust Center seed table designates it the Master Agreement; at most one template holds that designation.
- **Acceptance.** Trust Center's entry hold stops every signed-in user until the current version is accepted, individually or customer-wide by a Customer Administrator. MSA Section 2.4 gives each of those acceptances its legal effect, and Section 2.5 explains how a new version interacts with an executed order form.
- **Order forms.** The Order Forms module drafts, issues, prints, and signs order forms against the current version, or records one the parties signed outside the product with the signed copy attached, pins that version, records the signatories' names and titles exactly as confirmed, records the customer-wide acceptance at execution, renews auto-renewing forms in twelve-month terms, and records non-renewals. MSA Sections 3.2, 9.3, and Exhibit A describe the same form and the same events.
- **Online orders.** The Subscriptions module runs checkout, annual plans, and in-product cancellation. MSA Section 3.3 gives those purchases their terms.
- **Billing and collection.** The Invoicing and Collections members of this catalog bill executed order forms and follow up on what is unpaid. MSA Section 8 states the payment terms they apply and the notice the provider must give before suspending, which Collections performs.
- **Policies.** Each policy is generated from its own template in this directory and published in the Trust Center, and MSA Section 2.2 binds the current version (or, for a policy made Unpublished, its last published version) with term protection.

## 9. Negotiating with the Template

Most customer asks have a home in the Permitted Overrides, which means Customer Success can meet them on an order form without involving counsel:

| Customer ask | Where it goes |
| --- | --- |
| Net 45 or Net 60 | Override of Section 8.2 |
| Quarterly invoicing | Override of Section 8.2 |
| Price held flat at renewal, or a lower cap | Override of Section 8.7 |
| No automatic renewal | Auto-Renewal off on the order form; Section 9.3 already provides for it |
| 60 or 90 days' non-renewal notice | Override of Section 9.3 |
| Uptime commitment with Service Credits | Override of Section 7.3, stating the percentage, measurement, credit schedule, and claim period; the Refund Policy then governs how the credits are applied |
| Priority or Enterprise support | Support plan named on the subscription line; Section 7.1 picks it up |
| A stated export period, or export assistance included | Override of Section 5.10 |
| Affiliates in other countries using the seats | Section 3.6, Affiliates named on the order form |
| Health or payment card data in the product | Override of Section 5.9, only where the Specification says the product supports it |
| Ownership of a custom integration | Override of Section 6.7 for that deliverable |
| Fixed-fee implementation with milestones | Section 6.2 and the Specification on the service line |

Asks that reach past the list, such as a higher liability cap, an uncapped data breach, a different governing law, or an on-site audit beyond Section 13 of the DPA, are amendments. They should be rare precisely because the template already sits where a reasonable negotiation would end, and when one is needed it is signed as its own document by someone with authority to accept the risk, and attached to the order form for the record.

## 10. Maintaining the Template

Change the template through the planning process that governs this directory, then regenerate and publish a new version through Trust Center. A new version never edits a published one. When a change moves a section number, check every cross-reference in the template, in Exhibit A, in this guide, and in the Order Forms PRD's examples, because order form overrides cite sections by heading. When a change adds or removes a Permitted Override, update Section 3.4, Exhibit A.5, and Section 4.3 of this guide together. When a policy template changes in a way the MSA describes, such as the categories of Restricted Data, check that the MSA's description still matches.
