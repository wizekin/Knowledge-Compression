# Phase 0.3T — Source Snapshot and Locator Provenance

**Status:** planned; not implemented.  
**Dependency:** 0.3S.

## Objective

Make source/evidence links reproducible by recording exactly which bytes were captured, what they represent, and how each evidence span is located. Prevent a hash of a note or excerpt from being reported as a hash of an entire document.

## Inputs

The 0.3S schema candidate; original Phase 0/0.2 sources; accessible source bytes or an explicitly bounded excerpt bundle; existing claim/evidence links.

## Scope

1. Separate source work, edition, version, manifestation, captured snapshot, and locator.
2. Record URI, publisher, publication/update date, capture timestamp, content type, encoding, and exact byte scope.
3. Hash the actual captured bytes or a declared excerpt bundle; label digest scope precisely.
4. Define locators for pages, sections, paragraphs, table rows, timestamps, or other source-specific positions.
5. Preserve exact evidence text and offsets within the declared snapshot.
6. Record source relationships and the basis for source-independence claims.
7. Distinguish full-source, snapshot, excerpt-bundle, evidence-span, and canonical-record hashes.
8. Preserve revisions as separate snapshots.

## Deliverables

Source registry schema; snapshot manifest; locator model; frozen sample snapshots or bounded excerpt bundles; provenance validator; reproducibility tests and report.

## Acceptance criteria

- Every digest recomputes from its declared bytes.
- Manifest declares digest scope and content type.
- Every evidence span resolves within the declared snapshot.
- Revisions create new snapshot identity.
- Source overlap/independence is represented explicitly.
- A title or URL alone cannot pass as proof of captured bytes.

## Integrity warning

A matching SHA-256 proves byte identity of the hashed bytes. It does not prove source accuracy, logical entailment, or independence between publishers.
