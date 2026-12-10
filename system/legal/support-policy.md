---
title: Support Policy
format: system/legal-document
format_version: 3
created: 2026-12-10
created_by: springer@1to100.com
updated: 2026-12-10
updated_by: springer@1to100.com
---
# [Operating Entity Name] Support Policy

This Policy is published in the Trust Center at https://[Public Domain]/trust/support-policy. The Trust Center shows the Release it belongs to and the date of that Release. Support requests go to [Support Email]; security reports go to [Security Email].

## 1. Purpose

This Support Policy describes the support [Operating Entity Name] provides for the [Operating Entity Name] Services: the channels, hours, support plans, severity levels, response targets, escalation process, and the responsibilities of each party.

This Policy is incorporated into the [Operating Entity Name] Master Subscription Agreement (the **"Agreement"**) as a Policy under its Section 2.2, and is the support commitment the Agreement refers to in its Sections 7.1, 7.2, and 7.4. Where this Policy conflicts with the Agreement or with an Order Form, Section 2.3 of the Agreement decides which controls. Capitalized terms not defined here have the meanings given in the Agreement.

## 2. Scope

This Policy applies to support for the generally available production version of the Subscription Software. Support includes assistance with access, accounts, and sign-in; configuration questions; diagnosis of suspected defects; guidance on documented functionality; reasonable troubleshooting of platform behavior; assistance with import, export, and integration issues the Documentation covers; incident coordination for service-impacting issues; escalation of confirmed defects to engineering; and communication about known incidents, planned maintenance, and service degradation.

Professional Services, including custom development, custom integrations, managed services, consulting, training, implementation, and migration, are not support; they are ordered on an Order Form under Section 6 of the Agreement. Questions about Professional Services in progress go to the same channels and are answered under the Order Form that ordered them.

This Policy states the support [Operating Entity Name] provides. It does not describe what a product does. The support channels and features a product itself offers are those its Product Terms state, as Section 3.3 of the Agreement provides.

## 3. Support Channels

1. **Email:** [Support Email]  
2. **Other channels:** any further support channel that the Product Terms of a product state  
3. **Security reports:** [Security Email], under Section 16  
4. **Escalation:** [Support Email] with the subject line marked Urgent, under Section 9

A request sent through another channel, such as a personal email, chat message, or social media, is handled under this Policy only once [Operating Entity Name] confirms it through an approved channel. Where [Operating Entity Name] has assigned a customer success contact to Customer, that contact helps Customer use the Services and route requests, and a request sent to that contact is handled under this Policy once it is logged through an approved channel. A dedicated emergency channel is provided only where an Order Form states one.

## 4. Support Hours

Unless an Order Form or an enhanced support plan states otherwise, standard support hours are Monday through Friday, 9:00 AM to 5:00 PM in [Support Time Zone], excluding the public holidays observed at [Operating Entity Name]'s principal place of business, which [Operating Entity Name] gives Customer on request. Severity 1 issues receive business-hours coverage unless an Order Form states otherwise. Requests may be submitted at any time; response targets are measured during support hours unless the Customer's plan includes extended-hours or 24x7 coverage.

## 5. Support Plans

| Support plan | Intended for | Coverage | How it is obtained |
| :---- | :---- | :---- | :---- |
| Standard Support | Every Customer | Standard support hours and the Standard targets in Section 7 | Included with all Subscription Software |
| Priority Support | Customers that need faster response | Standard hours with the Priority targets in Section 7 and a named escalation path | Stated on the Order Form or in the Product Terms |
| Enterprise Support | Enterprise customers with critical workflows | The Enterprise targets in Section 7, 24x7 coverage for Severity 1 where the Order Form states it, business reviews, and designated escalation | Stated on the Order Form |
| Managed Support | Customers that need hands-on operational assistance | Configuration, administration, or managed workflows performed by [Operating Entity Name] | A Subscription Service on an Order Form under Section 6 of the Agreement |

A Customer whose Order Form and Product Terms state no plan receives Standard Support.

## 6. Severity Levels

| Severity | Description | Examples |
| :---- | :---- | :---- |
| Severity 1, Critical | The production Services are unavailable or a critical production function is unusable for most or all users, with no reasonable workaround | Full outage, major authentication failure, widespread inability to reach core functionality, confirmed cross-tenant data exposure |
| Severity 2, High | A major production feature is materially impaired for multiple users or a business-critical workflow is blocked, but the Services remain partly available or a workaround exists | Major integration failure, significant performance degradation, a core workflow failing for a team, a broken data sync with business impact |
| Severity 3, Medium | A non-critical issue affects functionality, a limited number of users, or a workflow with a reasonable workaround | A defect affecting some users, a configuration issue, a report discrepancy, an isolated integration error |
| Severity 4, Low | A question, documentation request, enhancement request, cosmetic issue, or minor issue with little immediate impact | How-to questions, minor interface issues, feedback, feature requests |

[Operating Entity Name] may reclassify severity based on the actual impact, available workarounds, affected users, and the information available during investigation, and tells Customer when it does.

## 7. Response Targets

Response targets are commitments to acknowledge a request and begin triage within the stated time. They are not resolution times, and they become service level commitments with Service Credits only where an Order Form states them under Section 7.3 of the Agreement.

| Severity | Standard | Priority | Enterprise | Update cadence |
| :---- | ----: | ----: | ----: | :---- |
| Severity 1 | 4 business hours | 2 business hours | 1 hour, 24x7 where the Order Form states it | Regular updates until mitigated or downgraded |
| Severity 2 | 1 business day | 4 business hours | 4 business hours | Periodic updates during active investigation |
| Severity 3 | 2 business days | 1 business day | 1 business day | Updates as meaningful progress occurs |
| Severity 4 | 3 business days | 2 business days | 2 business days | Updates as appropriate |

Resolution time depends on the nature of the issue, reproduction steps, Customer cooperation, third-party dependencies, and engineering complexity.

## 8. Support Process

[Operating Entity Name] reviews each request, classifies its severity, identifies the affected area, and determines whether it is a question, a configuration issue, a suspected defect, a service incident, a third-party or Customer-environment issue, or a feature request. It investigates using logs, telemetry, error reports, reproduction steps, and the information Customer provides; recommends workarounds, configuration changes, data corrections, or other mitigations where feasible; and treats a request as resolved when the issue is fixed, a reasonable workaround is provided, the behavior is confirmed as expected, the cause is in a third-party system or Customer's environment, the request is converted to a feature request, Customer does not provide requested information after reasonable follow-up, or the request is outside support scope.

## 9. Escalation

Customer may escalate when a Severity 1 or 2 issue is not receiving appropriate attention, a request has material business impact, severity appears misclassified, management review is needed, or a request is blocked, by emailing [Support Email] with the subject line marked Urgent and the ticket number, business impact, requested outcome, and deadline. [Operating Entity Name] escalates internally to support leadership, customer success, engineering, security, privacy, product, legal, or executive leadership as appropriate; an engineering escalation does not guarantee a fix date. Issues involving suspected unauthorized access, data exposure, or personal data are escalated under Section 17 of the Security Requirements Document and Section 8 of the Data Processing Addendum.

## 10. Customer Responsibilities

Customer maintains accurate account, billing, technical, administrative, and escalation contacts; submits requests through approved channels with the information needed to investigate, including screenshots, logs, timestamps, affected users or records, reproduction steps, and environment details; designates the administrators who may request account-level changes; manages its own users, roles, permissions, configuration, systems, networks, devices, browsers, identity providers, and integrations; keeps its users on supported browsers and configurations; exports Customer Data where its own policies or the law require it; validates its own workflows, automations, imports, and configurations; reports suspected defects, outages, security issues, and unauthorized access promptly; cooperates in good faith with troubleshooting; and keeps passwords, secrets, API keys, and Restricted Data out of support requests. Missing information or cooperation may delay response, mitigation, or resolution.

## 11. [Operating Entity Name] Responsibilities

[Operating Entity Name] provides support under this Policy and the applicable plan; maintains the approved channels; triages, classifies, and investigates requests; escalates confirmed defects and incidents; communicates about material service-impacting incidents; provides reasonable workarounds where available; keeps support records; limits support access to Customer Data to personnel with a legitimate need and handles it under the Agreement, the Data Processing Addendum, and the Security Requirements Document; and maintains reasonable administrative, technical, and organizational controls for support operations.

## 12. Protective Actions

[Operating Entity Name] may suspend or limit access, disable a feature, integration, API key, automation, or user, throttle excessive activity, block abusive or unlawful activity, roll back a configuration that threatens stability or security, quarantine content that violates the Agreement, or apply an emergency patch, only as Section 4.8 of the Agreement and Sections 7 and 8 of the API and Usage Policy permit, and tells Customer as those Sections require.

## 13. Support Limits

Unless purchased as Professional Services or stated on an Order Form, support does not include custom development, custom integrations, custom reporting, data cleanup or transformation beyond ordinary troubleshooting, business process consulting, legal, tax, compliance, or other professional advice, training beyond the Documentation and included onboarding, implementation or migration, dedicated or onsite personnel, support for unsupported browsers, devices, or third-party tools, support for Customer-created code, scripts, prompts, or integrations, root cause analysis reports, support outside standard hours, or guaranteed resolution times. [Operating Entity Name] may propose Professional Services or an enhanced plan for a request that exceeds these limits.

## 14. Exclusions

[Operating Entity Name] is not responsible for issues caused by Customer's systems, devices, browsers, networks, identity providers, configurations, data, imports, automations, or integrations; Customer's failure to follow the Documentation or to provide information, approvals, or cooperation; third-party services, APIs, vendors, or integration partners; force majeure events under Section 18.4 of the Agreement; Beta Features under Section 4.7 of the Agreement; Customer's modifications, misuse, or unauthorized access; Customer's failure to maintain the licenses, credentials, or third-party accounts it needs; or scheduled or emergency maintenance.

## 15. Third-Party Services and Integrations

[Operating Entity Name] supports the parts of an integration it controls. Customer maintains its third-party accounts, licenses, credentials, and API keys, complies with the third party's terms, and resolves issues caused by the third party's outages, changes, rate limits, or policies, as Section 4.9 of the Agreement provides. [Operating Entity Name] may modify or discontinue an integration where security, stability, legal compliance, or a vendor change requires it, with the notice Section 4.6 of the Agreement requires for a feature the Specification describes as part of what Customer ordered.

## 16. Security Support

Customer reports suspected security issues to [Security Email] with a description, the affected account, user, system, or record, the date and time observed, reproduction steps where applicable, supporting detail, and whether Customer Data or personal data may be affected. [Operating Entity Name] handles the report under Section 17 of the Security Requirements Document, and notification of a confirmed incident follows that Section and Section 8 of the Data Processing Addendum.

## 17. Data Access During Support

To provide support, [Operating Entity Name] personnel may access Customer's account information, configuration, logs, usage information, metadata, support history, and, where necessary, Customer Data. Access is limited to personnel with a legitimate need and is handled under the Agreement, the Data Processing Addendum, and the Security Requirements Document. Customer does not include passwords, API keys, private keys, access tokens, or Restricted Data in a support request unless [Operating Entity Name] requests them through a secure, approved process.

## 18. Maintenance and Service Changes

[Operating Entity Name] performs scheduled maintenance to maintain, secure, update, or improve the Services, and gives at least 48 hours' notice, by email to Customer Contacts or within the Services, of scheduled maintenance expected to affect availability. Emergency maintenance needed to protect security, stability, data integrity, or availability may be performed without advance notice, with notice as soon as practicable afterwards. Changes to the Services follow Section 4.6 of the Agreement.

## 19. Defects, Feature Requests, and Roadmap

[Operating Entity Name] uses commercially reasonable efforts to investigate confirmed defects in generally available functionality and resolves them through a patch, workaround, documentation update, configuration change, or scheduled release. Requests for new features or changed behavior are feature requests, which [Operating Entity Name] has no obligation to build unless an Order Form says so. Roadmap information, estimated release dates, and product direction are informational and not commitments unless stated in an Order Form.

## 20. Communications and Records

[Operating Entity Name] communicates about support through ticket updates, email to Customer Contacts, notices within the Services, incident and maintenance notices, and customer success communications; legal notices follow Section 18.2 of the Agreement. [Operating Entity Name] retains support tickets, communications, logs, diagnostic information, and attachments for support, quality, security, and compliance purposes, handled under the Agreement and the Data Processing Addendum.

## 21. Abuse of Support

[Operating Entity Name] may limit support access where Customer or its users abuse, harass, or threaten support personnel, submit excessive, duplicative, or bad-faith requests, use support to obtain unauthorized access or information, misrepresent facts or manipulate severity, repeatedly refuse reasonable troubleshooting steps, or breach Section 4.4 of the Agreement or the API and Usage Policy, and tells Customer when it does.

## 22. Changes to this Policy

[Operating Entity Name] may update this Policy by publishing a new Release in the Trust Center under Section 2.2 of the Agreement, subject to the commitment that Section makes.
