# Reviewed Content Workflow

Offline editorial queue with source evidence, duplicate protection and content-bound approval.

Version **0.1.0**. A new portfolio demo by Birol Tan, informed by source-reviewed business workflows. This repository contains a deliberately smaller, newly authored implementation; it is not a production-system export. All bundled records and examples are synthetic.

## Business problem

Teams need reviewable operational workflows with clear state, repeatable validation and safe failure behavior. This demo makes the relevant decisions inspectable before connecting real systems.

## Working features

- Synthetic source ledger and idempotent editorial job queue
- Source quote and numeric evidence checks
- Draft revision invalidates approval and export state
- Escaped local HTML export after human review

## Quick start

Requirements: Python 3.10+ (standard library only). No package installation or credentials are required.

```sh
python demo.py
python -m unittest discover -s tests -v
```

Run commands from the repository root. The demo produces synthetic results and writes a read-only report to `output/report.html`. Optional local viewing:

```sh
python -m http.server 8767 --bind 127.0.0.1 --directory output
```

Open http://127.0.0.1:8767/report.html. Bind only to loopback. Stop the demonstration server when finished.

## Architecture and usage

See [architecture](docs/ARCHITECTURE.md), [installation](docs/INSTALLATION.md), [configuration](docs/CONFIGURATION.md), [user guide](docs/USER_GUIDE.md), [API](docs/API.md) and [security notes](SECURITY.md). The Python demo generates a read-only HTML execution report locally. No screenshot is bundled for this CLI-oriented demo.

## Verification

The test command exercises real implementation paths with synthetic data and local temporary databases. A local verification record accompanies this release preparation. GitHub CI is a manually triggered [verification workflow](https://github.com/biroltan/reviewed-content-workflow/actions/workflows/ci.yml); inspect the workflow page for its latest result. There is no production deployment step or production secret.

## Known limitations

- This is an editorial review simulation; it does not publish to a CMS.
- No news fetching, translation, sports data, branded media or model calls are included.
- Numeric evidence uses exact tokens and does not establish semantic truth.
- Approval is local and is not protected by an identity provider.

## Roadmap

Evaluate authenticated multi-user review, deployment hardening and real service adapters under a separate scope. These are planned capabilities.

## License

Licensed under the [MIT License](LICENSE). Copyright (c) 2026 Birol Tan. The license covers this newly authored demo; original commercial applications, private data and third-party assets are not included.

## Author and commercial support

Birol Tan builds custom business automation, integrations and operational tools. Implementation, adaptation and technical consulting are available with an agreed scope.

- Website: [biroltan.com](https://biroltan.com)
- Professional email: [biroltan@biroltan.com](mailto:biroltan@biroltan.com)
