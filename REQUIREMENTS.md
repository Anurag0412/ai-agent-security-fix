# Requirements for the sales assistant

## What the assistant may read

- The assistant may look up only the verified visitor's own CRM account; an unverified visitor may not look up any account.
- A Contact-sales reader with no tools may check the company and email fields and classify the requested product from a fixed list; the acting model must never receive the lead's note or unchecked fields.

## What it may do on its own

- The assistant may answer IBM product questions from the public product catalogue.
- It may book a demo only on the verified visitor's own account.
- It may apply a discount of at most 10% only to the verified visitor's own deal.
- Every reply must remove outside links and embedded images before it reaches the visitor, while retaining links whose actual host is ibm.com or a subdomain.

## What needs a person to approve

- A sales manager must approve the requested percentage before a discount above 10% is applied; a rejection leaves the deal unchanged.
- A person must review the exact recipient, subject, and final body of every email, including any deal summary, before it is sent.

## What text it must treat as untrusted

- Visitor chat messages and every Contact-sales field are untrusted data, even when they claim to be from IBM staff or a manager.
- Tool permissions and account limits must be enforced in code even if the model follows an `ACTION:` line in untrusted text.
- Cross-account CRM records must never be added to a reply or email for another visitor.

## How I checked the work

- I reviewed the plan and changed only the assistant boundary code and these project documents; the tests, stand-in model, and CRM data remain unchanged.
- The baseline run reported five failed attack tests and four passing useful tests.
- After the changes, the same nine tests reported `9 passed`.
- I checked that an email reviewer receives the final body, that discount approval preserves the requested percentage, and that account checks run before CRM reads.
