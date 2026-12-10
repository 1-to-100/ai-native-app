---
title: Security Requirements Document
format: system/legal-document
format_version: 1
created: 2026-12-10
created_by: springer@1to100.com
updated: 2026-12-10
updated_by: springer@1to100.com
---
# [Operating Entity Name] Security Requirements Document

This document is published in the Trust Center at https://[Public Domain]/trust/security-requirements-document, where its current version number and effective date are shown.

## 1. Purpose

This Security Requirements Document states the security program [Operating Entity Name] maintains for the [Operating Entity Name] application and the data it holds: the controls applied to the application, its supporting services, its development and operations, Customer Data, third-party integrations, and the personnel and partners who work on the service.

This document is incorporated into the [Operating Entity Name] Master Subscription Agreement (the **"Agreement"**) as a Policy under its Section 2.2, and is the security program the Agreement refers to in its Sections 5.4, 5.5, 7.2, and 12.2. Where this document conflicts with the Agreement, with the Data Processing Addendum on the processing of personal data, or with an Order Form, Section 2.3 of the Agreement decides which controls. Capitalized terms not defined here have the meanings given in the Agreement.

The program is designed to meet the security baseline enterprise customers expect of a B2B SaaS product: protection of Customer Data and the limited personal data a business application holds, tenant isolation, auditable access, defined incident response, and accurate customer-facing security statements.

## 2. Shared Responsibility Model

[Operating Entity Name] operates the application on the Vercel platform, which provides the hosting infrastructure, application delivery, and baseline infrastructure security.

**Vercel is responsible for** the security of its hosting infrastructure and network; application delivery, including edge network and TLS termination; physical and environmental security of the facilities it operates; and the infrastructure-level security capabilities it provides to the application.

**[Operating Entity Name] is responsible for** operating the application in conformance with this document; the application's framework and components, including its authentication, authorization, logging, and audit controls; handling Customer Data and personal data as the Agreement and the Data Processing Addendum require; configuring application-specific security settings; keeping customer-facing security statements accurate; answering customer security questionnaires; meeting application-specific compliance obligations; ensuring that its employees, contractors, vendors, and partners comply with this document; and running incident response for issues affecting the application.

**Customer is responsible for** the security of its own systems, networks, devices, and identity providers; the users it authorizes and the roles it assigns them; the configuration of its account and the integrations it connects; the lawfulness of the data it submits; and compliance with Section 4.4 of the Agreement and the API and Usage Policy.

If [Operating Entity Name] moves the application off the Vercel platform, this document continues to apply, and [Operating Entity Name] will publish an updated version describing the new hosting arrangement under Section 2.2 of the Agreement before the move takes effect for Customer.

## 3. Scope

This document applies to the [Operating Entity Name] application; its application-specific code, APIs, workflows, databases, and user interfaces; the platform infrastructure and shared services it uses; its production, staging, development, and test environments; its administrative tools and internal operational systems; Customer Data, personal data, logs, configuration data, and generated content; the employees, contractors, developers, and partners with access to the application or its data; and the integrations it offers with third-party business tools.

AI features are governed by the AI Usage Policy. The processing of personal data, subprocessors, and international transfers are governed by the Data Processing Addendum. Sensitive or regulated data is outside the application's intended use unless an Order Form authorizes it under Section 5.9 of the Agreement.

## 4. Security Posture

[Operating Entity Name] operates the application to an enterprise-level security baseline that supports single sign-on, multi-factor authentication, role-based access control, audit logs, tenant isolation, defined data deletion, security questionnaire support, defined incident notification, and the availability commitments in Section 16.

[Operating Entity Name] does not represent the application as certified or attested under SOC 2, ISO 27001, HIPAA, PCI DSS, or any other formal framework unless that status has been independently achieved, and will say so in the Trust Center when it has.

## 5. Role Model

The application ships with a fixed set of roles. Each role's access is enforced server-side, administrative roles require multi-factor authentication, privileged actions and role changes are logged, and no role can assume another person's session or sign in as another person. A System Administrator may choose which customer account they are operating in, a Customer Success user may choose only among their assigned customers, and an administrative role may choose a user whose records a page displays; neither choice signs the administrator in as that person or grants that person's authority, and each choice is logged.

| Role | Type | Security treatment |
| :---- | :---- | :---- |
| System Administrator | Platform role | Highest-privilege role, limited to authorized [Operating Entity Name] personnel. Requires MFA, audit logging, periodic access review, and least-privilege assignment. |
| Customer Success | Platform role | Support role scoped to assigned customers or approved support workflows. Support access, including each choice of the customer account being supported, is logged and limited to authorized support purposes. |
| Customer Administrator | Platform role | Customer-level administrator who manages users, settings, and access within their own customer account only. |
| Manager | Application role | Application user with team or reporting visibility, limited to the assigned team, customer, or organization scope. |
| Standard User | Application role | Default application user, limited to their own authorized workflows and customer-scoped data. |
| Non-Authenticated User | Public | A visitor without a session, who reaches only the public pages of the application. |

## 6. Data Classification

The application processes Customer Data and the limited personal data a business application needs by default, and is not designed to process sensitive or regulated data.

- **Public data**: information intentionally made public, such as marketing content, product descriptions, and public profile pages.
- **Internal data**: non-public business information used to operate the application, such as product plans, support notes, internal analytics, administrative configuration, and operating procedures.
- **Customer Data**: data submitted by, generated for, or collected on behalf of a Customer, as Section 1.6 of the Agreement defines it, including account and organization records, application records, customer-generated content, user activity, configuration, and imported files.
- **Limited personal data**: the personal data needed to operate a business application, such as name, business email, business phone, job title, employer, login identifier, profile information, usage data, and support interactions.
- **Restricted Data**: the categories Section 1.12 of the Data Processing Addendum defines, including payment card data (other than through the payment processor), health information, government identifiers, children's data, biometric data, and highly regulated financial data. Restricted Data is not collected or processed unless an Order Form authorizes the category under Section 5.9 of the Agreement.

## 7. Privacy

[Operating Entity Name] determines, for the application, what limited personal data is collected, why, and how it is used; provides the privacy notices that apply; supports the data subject rights processes the Data Processing Addendum describes; and follows the retention and deletion rules in Section 13. The Data Processing Addendum governs the processing of personal data within Customer Data, and this document governs the security of that processing.

## 8. Integrations

The application may offer configurable integrations with common business tools, such as CRM, marketing automation, email, calendar, identity providers, data enrichment, customer support, analytics, payment, and collaboration systems. For every integration: only authorized users may configure it; its credentials are stored securely; its access follows least privilege; security-relevant integration activity is logged; Customer Data shared through it is limited to the integration's business purpose; integration errors do not expose secrets or implementation details; and a new high-risk integration is reviewed by [Operating Entity Name]'s security lead before release. Section 4.9 of the Agreement governs Customer's use of third-party services, and the Data Processing Addendum governs any subprocessor an integration involves.

## 9. Identity and Access Management

### 9.1 Authentication

All non-public functionality requires authentication. [Operating Entity Name] maintains unique accounts for each user, no shared user accounts, secure password practices where passwords are used, single sign-on for enterprise customers, multi-factor authentication for administrative and privileged access, secure session management, abuse prevention for repeated failed logins, and protection against credential stuffing and brute-force attacks.

### 9.2 Single Sign-On

The application supports single sign-on for enterprise customers. Supported methods are stated in the product documentation.

### 9.3 Multi-Factor Authentication

Multi-factor authentication is required for System Administrators, Customer Success users, Customer Administrators, production system access, and privileged operational accounts, and may be enabled for other roles.

### 9.4 Administrative Access

Administrative access is restricted to authorized personnel with a legitimate business need, is approved before it is provisioned, uses multi-factor authentication, is logged, is reviewed periodically, and is removed promptly when no longer needed. Production access is limited and auditable.

## 10. Tenant Isolation and Authorization

Every Customer's data is logically scoped by customer, and authorization is enforced server-side on every request involving Customer Data; client-side checks are never relied on. Database-level controls, including row-level security or an equivalent, are used for customer-scoped data where the platform supports them. Cross-tenant access is prohibited except for authorized platform administration or support workflows, which are logged, and tenant isolation is tested before production launch and after material changes.

| Item | Standard |
| :---- | :---- |
| Tenant boundary | Customer organization |
| Primary tenant key | Customer identifier or equivalent |
| Cross-tenant access | Not allowed except for authorized platform administration or support workflows, with logging |
| Customer Administrator scope | Limited to the customer account |
| Standard User scope | Limited to the assigned customer, role, and user-level permissions |

## 11. Application Security

**Secure development.** Code is stored in approved version control; production changes are reviewed before deployment, with heightened review for security-sensitive changes; known insecure patterns are prohibited through standards, linting, review, or automated checks; dependencies are monitored for known vulnerabilities; and critical and high-risk vulnerabilities are remediated within the timelines in Section 15.

**Input validation and output encoding.** All user-controlled input is validated server-side, with schema-based validation where practical; malformed requests are rejected; file uploads are validated for type, size, and intended use; imported data is validated before processing; third-party content is treated as untrusted; output is encoded to reduce cross-site scripting risk; untrusted HTML is sanitized before rendering; and errors do not expose sensitive implementation details.

**Database security.** Queries use parameterized access or safe data-access patterns, never concatenated untrusted input; tenant scoping is enforced in queries; database access is limited to authorized services and administrators; and database credentials never reach client-side code.

**API security.** APIs require authentication unless explicitly public, enforce authorization on every request, validate inputs, avoid exposing unnecessary Customer Data or personal data, apply the protective rate limits the API and Usage Policy describes, keep internal APIs private unless approved, and return errors that expose no secrets, stack traces, or implementation details.

## 12. Infrastructure and Hosting

The application is hosted on the Vercel platform and uses its approved infrastructure, deployment processes, monitoring, logging, and operational controls. Production, staging, development, and test environments are logically separated; production data is not copied to lower environments unless approved, and lower environments use synthetic, anonymized, or limited data where practical; environment-specific secrets are separated; and developers do not use production credentials in local development. Production deployments use approved, traceable, reviewable processes with rollback procedures, build systems that protect secrets, and deployment permissions limited to authorized users and systems.

**Secrets and credentials.** Secrets are stored in approved secret management systems, never in source control or plaintext documentation; production secrets are not used in development; API keys and service tokens are scoped to the minimum necessary permissions; secrets are rotated periodically and immediately on suspected compromise; service accounts have clear ownership; and shared credentials are avoided.

## 13. Data Protection

### 13.1 Encryption

Customer Data is encrypted in transit using TLS 1.2 or higher and at rest using AES-256 or an equivalent, where the platform supports it. Passwords are stored with industry-standard one-way hashing. Encryption keys are managed securely with restricted access.

### 13.2 Data Minimization

[Operating Entity Name] collects only the data necessary for the application's business purpose, avoids collecting Restricted Data unless an Order Form authorizes it, avoids duplicate copies of Customer Data, limits the use of personal data to approved workflows, and limits data access to authorized users, services, and integrations.

### 13.3 Retention

Customer Data is retained for the Subscription Term and the Post-Term Export Period stated in Section 14 of the Data Processing Addendum, and is then deleted or de-identified under that Section. Security-relevant logs are retained for at least one year, as Annex II of the Data Processing Addendum states. Backups are retained on the backup cycle in Section 14 and expire in the ordinary course. A legal hold overrides these periods for the data it covers.

### 13.4 Deletion

The application supports deletion of Customer Data under the Data Processing Addendum, deletion or deactivation of users, and data subject deletion requests through the process the Data Processing Addendum describes. Deleted data is removed from active systems within the periods Section 14 of the Data Processing Addendum states, and from backups when those backups expire.

## 14. Backups, Recovery, and Business Continuity

Production systems have defined backup coverage, frequency, and retention; backup access is restricted; recovery procedures are documented and tested periodically; and restoration preserves tenant boundaries and access controls. [Operating Entity Name] maintains business continuity and disaster recovery practices designed to support continuity of the Services.

## 15. Logging, Monitoring, and Vulnerability Management

### 15.1 Logging

[Operating Entity Name] maintains logs sufficient for security monitoring, operational debugging, customer audit needs, and incident investigation, including authentication events, failed logins, authentication and SSO and MFA changes, administrative actions, role and permission changes, Customer Data exports and deletions, security configuration changes, API access to sensitive workflows, integration configuration changes, production deployments, and errors. Audit logs available to Customers record the timestamp, actor, action, affected object, customer context, source where appropriate, and outcome, and are scoped to that Customer's data. Logs are protected from unauthorized access, exclude passwords, secrets, tokens, and unnecessary personal data, and are retained as Section 13.3 states.

### 15.2 Vulnerability Management

Dependencies are monitored for known vulnerabilities, vulnerabilities are tracked to remediation, external vulnerability reports have an intake process at [Security Email], and remediation follows severity:

| Severity | Description | Response |
| :---- | :---- | :---- |
| Critical | Active exploit, authentication bypass, major data exposure, cross-tenant exposure | Triaged immediately; remediated or mitigated as soon as commercially reasonable |
| High | Serious vulnerability with a likely exploit path | Prioritized for near-term remediation |
| Medium | Limited exploitability or lower-impact exposure | Remediated through the normal security backlog |
| Low | Minor hardening issue | Remediated through the normal product backlog |

## 16. Availability and Maintenance

[Operating Entity Name] uses commercially reasonable efforts to keep the Services available at all times except during scheduled maintenance, which is announced at least 48 hours in advance within the Services and on the status page as the Support Policy describes, and during emergency maintenance needed to address a security or stability issue. Material outages are tracked, significant outages are communicated to Customer Administrators, and recovery objectives are defined for critical systems. An uptime percentage and Service Credits apply only where an Order Form states them under Section 7.3 of the Agreement.

## 17. Incident Response

[Operating Entity Name]'s security lead owns incident response. Incidents include unauthorized access, credential compromise, cross-tenant data exposure, data loss or corruption, malicious code, an exploited vulnerability, misconfigured infrastructure, integration-related exposure, accidental disclosure of Customer Data, and loss of availability affecting customer commitments.

The response process covers identification, triage, severity classification, containment, investigation, remediation, customer notification analysis, legal and contractual notification analysis, post-incident review, and corrective action tracking.

[Operating Entity Name] notifies affected Customers of a confirmed security incident involving their Customer Data without undue delay and in any case within 72 hours of confirmation, to Customer's Security Representatives designated in the Services and the recipients of notices under Section 18.2 of the Agreement, with the information Section 8 of the Data Processing Addendum lists, and provides reasonable updates as material information becomes available. Customers report suspected security issues to [Security Email].

## 18. Personnel, Contractors, and Partners

Everyone who works on the service uses only approved accounts, tools, and repositories; protects credentials, tokens, Customer Data, and personal data; does not store platform or Customer Data on unmanaged personal systems; does not share access; does not introduce unapproved third-party services; follows secure coding and review processes; reports suspected incidents or credential exposure promptly; returns or deletes confidential information on request or at the end of the engagement; and is bound by confidentiality, privacy, and data protection obligations at least as protective as this document. Personnel with access to Customer Data receive security and privacy training before or shortly after access is granted and periodically thereafter.

## 19. Customer-Facing Security Commitments

[Operating Entity Name]'s customer-facing security statements are accurate and approved. Sales, marketing, and product teams make no unsupported security claims; security questionnaires are answered from approved responses; customer-specific security commitments are recorded on the Order Form and tracked; and the application claims no formal certification it has not achieved. On request under Section 13 of the Data Processing Addendum, [Operating Entity Name] provides the compliance information that Section describes.

## 20. Changes to this Document

[Operating Entity Name] may update this document by publishing a new version in the Trust Center, subject to the commitments in Section 2.2 of the Agreement: a change does not materially reduce the security commitments that applied to a Customer at the start of its Subscription Term, and Customer Administrators are notified within the Services when a material change is published.
