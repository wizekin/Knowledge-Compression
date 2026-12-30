# Phase 0.3T — Source Snapshots and Locator Provenance

**Status:** complete for the defined excerpt-bundle provenance scope. GitHub Actions run 38 passed 18/18 tests and the runner; no full publisher-document capture is claimed.

## Purpose

Add a versioned provenance sidecar to the 0.3S canonical capsule without changing the 0.3S wire format. It separates source work/edition/version/manifestation identity, the bytes actually captured, excerpt bundles, locators, evidence spans and canonical-record hashes.

## Important scope boundary

The existing Phase 0/0.2 capsules do **not** contain complete publisher-page or PDF bytes. They contain source metadata, one short captured_excerpt field for some sources, paraphrased excerpt records, and publisher locator text such as page/line references.

Phase 0.3T therefore snapshots exactly those available bytes into local UTF-8 excerpt-bundle files. It does not label them as complete source documents. Captured source excerpt text and capsule paraphrases are stored as different segment kinds. Existing publisher locators are preserved but explicitly marked as not resolved against the local excerpt bundle.

No source version is inferred from a publication date. Missing version identifiers remain unknown. Each snapshot ID is content-addressed over canonical identity metadata plus exact snapshot bytes, so a changed declared version or changed capture yields a new snapshot identity.

## Hash scopes

| Hash | Exact scope |
|---|---|
| Snapshot content SHA-256 | Exact bytes in the referenced .txt excerpt-bundle file |
| Snapshot identity SHA-256 | Canonical identity JSON bytes + NUL byte + exact snapshot content bytes |
| Excerpt text SHA-256 | Exact UTF-8 bytes selected by one local byte-range locator |
| Evidence-span SHA-256 | Exact UTF-8 bytes for the excerpt linked to an evidence record |
| Canonical record SHA-256 | Canonical JSON UTF-8 bytes of one 0.3S record |
| Canonical capsule SHA-256 | Canonical JSON UTF-8 bytes of the complete capsule object |
| Full publisher-document hash | Not computed; source-document bytes are absent |

Hashes establish byte identity within their declared scope. They do not establish authenticity, publisher origin, factual truth, or completeness.

## Record distinctions

- **Work:** provisional identity attached to one source record; cross-publisher work equivalence is not inferred.
- **Edition:** declared publication date when present.
- **Version:** separate field; unknown unless the source record supplies it.
- **Manifestation:** declared URL, not proof that its content was captured.
- **Snapshot:** exact local capture of the available excerpt bundle.
- **Locator:** local UTF-8 byte range that resolves against the stored bundle; original publisher locator text remains separate.
- **Evidence span:** a verified local span linked from an evidence record to its excerpt.
- **Canonical record hash:** a digest of one canonical record, not its source document.

## Run

From repository root:

    python -m unittest discover -s Phase_0_3T/tests -v
    python Phase_0_3T/run_phase03t.py

Python standard library only. The runner writes manifests, exact snapshot bytes and a report under Phase_0_3T/output/.

## Explicit limitations

- No full publisher document snapshots are available in the inputs.
- External line/page locators cannot be resolved against excerpt-only local snapshots.
- Source URL and publication date are metadata, not verified edition/version identity.
- The phase does not verify the accuracy of paraphrases or source claims.
- A successful provenance check does not establish semantic correctness or compression advantage.
