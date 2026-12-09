# Governance and extension

Version 1.1.0 refines the initial 1.0 design contract on 6 December 2026. The repository is the source of truth; screenshots and the ZIP are derived artifacts. Keep theme roles and component semantics stable; add tokens only for repeated meaningful needs. Prefer composition over a new variant for every screen.

Change procedure: describe the user problem, update canonical tokens/contracts, regenerate CSS, exercise both themes and keyboard paths, inspect mobile/tablet/desktop, then update the audit and changelog. Patch versions fix rendering or documentation, minor versions add compatible components, major versions rename/remove contracts. Document migrations before removing a public token.

New component review asks: Is there a native HTML element? Does it cover pending/error/empty states? Does its text explain recovery? Is its state perceivable without colour? What happens at 320px and with a long path? Is the backend capability real? Does it require persistence or an endpoint that does not exist?

Design owner and implementer can be the same person at this project stage. Avoid committee roles and package infrastructure until collaboration requires them. Do not call the live application production-ready until real generation, source support, operational limits and assistive-technology use have been tested.

## Changelog

- 1.1.0: geometric logo reconstruction, optical small master, explicit original backup, research/quality framework, licensed icon subset, expanded token adoption and deeper accessibility/behaviour verification.

- 1.0.0: Focus folio identity, two themes, token source/generator, self-hosted typography, component handbook, multi-view responsive prototype, explicit failure states, implementation documentation and audit evidence.
