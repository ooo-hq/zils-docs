# Documentation standards

This repository owns the public documentation website. Keep model execution,
hosted services, application code and SDK implementations in their owning repos.

- Verify commands, package availability and model pins against current source.
- Distinguish training profiles from inference aliases, implementation from live
  availability, and historical measurements from current guarantees.
- The z3-mini founding baseline retains the immutable d3-mini profile and is
  the `stable` base for text and image jobs. Since 7 December 2026 `latest` is a
  hand-picked weekly soup profile (`d3-mini-4.5b-YYYYwNN`, parent d3-mini); read
  the current one from `GET /v1/config` instead of hard-coding it outside dated
  changelog entries. JevK5, Imajev, H2O and Kev are retired; name them only
  in dated research records.
  Miners execute model workloads. Development hardware is only for bootstrapping
  and testing, not the permanent execution architecture.
- Preserve existing public URLs, evidence bytes and third-party license notices.
- Never publish credentials, private host details, customer data or local paths.
  Keep operational notes in ignored `.private/` directories.
- Run `npm --prefix docs-site run check` before publishing. Review new examples
  against the relevant SDK/API without creating paid jobs or exposing credentials.
