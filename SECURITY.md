# Security policy

Use synthetic data only. Do not expose this demonstration to an untrusted network. No production credentials, customer records, private source history or proprietary media are required. Application text and model output are data; they cannot grant approval or alter transport settings.

The default examples and tests operate offline. They do not send email, publish content, charge payments, start models or access a production database. The local AI adapter has a separately gated loopback-only live transport; the demo never enables it.

SQLite and local approval records are a demonstration, not a multi-user security boundary. Add authenticated authorization, persistent audit controls, backups and deployment hardening before adapting a real system.

To report a suspected issue, contact biroltan@biroltan.com with a minimal synthetic reproduction. Never include tokens, passwords or customer data in an issue or email.
