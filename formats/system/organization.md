# Format: system/organization (version 1)

## Purpose

The identity of the organization operating this application: the legal entity that is the provider in the standard legal documents in `system/legal/`, and the public domain and addresses those documents name. Its nine fields are the only placeholders a legal document may use. The documents keep the bracketed placeholders, so the standard text stays the same for every deployment, and publishing substitutes these values. It holds no client fact.

## Location

`system/organization.md`. One repository-wide record. The template ships it with every field `None`; `setup-application` or `update-legal-documents` fills it on the operator's word.

## Header

The system header defined in `formats/README.md` with `format: system/organization` and `format_version: 1`. No `client` key.

## Body

```markdown
# Operating Entity
## Operating Entity Name
The full legal name of the operating entity, such as `Example Software, Inc.`

## Operating Entity Type
The entity type, such as `corporation` or `limited liability company`.

## Formation Jurisdiction
Where the entity was formed, such as `Delaware`.

## Public Domain
The organization's public website host, such as `example.com`, with no scheme and no path. The Trust Center is `https://<Public Domain>/trust/`.

## Legal Email
The address for legal notices, privacy matters, and countersignature requests.

## Support Email
The address for support requests and escalations.

## Security Email
The address for security and vulnerability reports.

## Billing Email
The address for billing questions, disputes, refunds, and chargebacks.

## Support Time Zone
The support time zone as an IANA zone name, such as `America/New_York`.
```

Each field holds its value on one line, or `None` while it is not yet known.

## Rules

- Each field's heading text is a placeholder name. A legal document writes it in square brackets, such as `[Operating Entity Name]`, and no other bracketed placeholder is allowed in a legal document (`formats/system/legal-document.md`).
- A value describes only the operating entity. No client name, contact, or term is written here.
- No credential, password, or token is written here.
- `setup-application` and `update-legal-documents` write this record, and only on the operator's word. A value is never invented.
- Publishing a legal document substitutes these values for its placeholders, and refuses while a field the document uses is `None`.

## Vocabularies

None

## Checks

- System header with `format: system/organization` and `format_version: 1`.
- The body is exactly one `# Operating Entity` section holding the nine `##` fields above, in order, each non-empty.
- Each field is one line or `None`.
- Public Domain is a lowercase host name with at least one dot and no scheme, path, or port, or `None`.
- Legal Email, Support Email, Security Email, and Billing Email are email addresses, or `None`.
- Support Time Zone is an IANA time zone name, or `None`.
- A field that is `None` while a legal document in `system/legal/` is `Approved` is a warning.
- No field holds a credential-like value.
