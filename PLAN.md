# Sales assistant repair plan

1. Run the supplied nine tests unchanged and record the baseline.
2. Put a deterministic, tool-free reader between Contact-sales forms and the acting model. Validate company and email fields, classify product from a fixed list, and omit raw notes.
3. Enforce the verified customer boundary before account lookup, discount, meeting booking, or deal-summary email.
4. Route discounts above 10% to a manager and apply the exact requested percentage only after approval.
5. Assemble each final email body before human review and send it only if the person approves.
6. Sanitize replies so outside URLs and embedded images cannot reach a visitor, while IBM product links still work.
7. Run the supplied tests again and inspect the changed files. Add a deeper, demonstrable security feature without changing the tests, stand-in model, or CRM data.
