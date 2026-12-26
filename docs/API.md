# Implementation API

`validate_sources(sources)` accepts 1 to 10 source objects with `id`, `url`, `text`. HTTPS URLs are references only; they are never fetched.

`EditorialQueue(connection=None)` defaults to in-memory SQLite. `enqueue(topic, sources)` returns `(key, created)`; source ordering is canonical and changed content creates a new job. `draft(key, title, body, evidence)` validates bounds, repeated paragraphs, exact source quotations and numeric support.

Evidence items contain `source_id` and `quote`. Numeric tokens in the title/body must be supported by the exact quote multiset. This intentionally conservative rule does not normalize locale-specific numbers or prove semantic truth. Source quotations must be reviewed by a human.

`approve(key, reviewer)` binds the current title/body/evidence/source fingerprint. Revising a draft removes approval. `export(key)` returns escaped HTML and records `exported` locally. It does not upload, schedule or publish anything.

States are `waiting_draft`, `waiting_review`, `approved`, `exported`. Reviewer labels are local metadata; authenticated approval and concurrent editorial controls are outside this demo.
