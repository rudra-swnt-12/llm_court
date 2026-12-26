# Architecture decisions

- Keep the baseline graph as the legacy advisory workflow. Introduce verified cases through bounded worker contracts while preserving baseline case rows.
- Bind evidence to both revision identifier and SHA-256 source digest. An appeal verifies its own criterion and retains its predecessor.
- Use bounded AST comparison interpretation for the first verification profile. This supports cases and demos without remote execution.
- Generate the replay fixture from actual verifier records. The case and jury responses are explicitly synthetic.
- Use the existing SQLAlchemy/PostgreSQL stack for claim fencing and events. A confirmed case takes one bounded deterministic job and requires no message broker.
- Use authored CSS and semantic HTML to preserve the requested editorial and structural visual identity. The development showcase stays behind Vite's development flag.
