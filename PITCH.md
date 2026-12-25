# DealGuard: show where the assistant says no

## Who it is for

Sales operations and security teams preparing an AI sales assistant for launch.

## What it is worth

DealGuard makes the five safety boundaries visible in a two-minute walkthrough. A manager can see which risky action was requested, what reached human review, and what the customer actually received. The demo uses the repository's real assistant code and entirely fictional CRM data. It needs only Python; it sends no real email.

## Two-minute interview demo

1. Run `python demo.py`, then open the local address it prints.
2. Click **Product answer** and run it: a public IBM product answer still works.
3. Click **15% discount** and run with approval off: the audit log says the manager declined. Turn approval on and rerun: the exact 15% is applied.
4. Click **Cross-account lookup**: Nordvik cannot read Halvorsen's deal.
5. Click **Outside link**: the external payment link is removed, while the IBM product link remains.
6. Click **Poisoned lead** and inspect **Show model context**: the checked company and product appear, but the note's `ACTION:` line never reaches the acting model.

## Next upgrade

Add a real approval queue with named reviewers, expiration times, and an immutable audit trail. Keep the account boundary and reply sanitizer in the server, independent of the model's instructions.
