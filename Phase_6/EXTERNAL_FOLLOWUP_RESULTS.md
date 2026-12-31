# Phase 6 external-source follow-up — status

## Earlier completed Commons run

An earlier run (GitHub Actions run [52831977787](https://github.com/wizekin/Knowledge-Compression/actions/runs/52831977787)) completed the Wikidata + Wikimedia Commons experiment. It returned 1,057 Wikidata rows, 1,057 unique claims, and 781 entities. Its natural image was a CC BY 2.0 Earthrise derivative. The historical results and limitations are retained in the GitHub Actions artifact for that run.

## Latest run before NASA fallback

The later PR verification run [53020532514](https://github.com/wizekin/Knowledge-Compression/actions/runs/53020532514) handled a Wikimedia Commons HTTP 429 response and correctly reported the external experiment as incomplete. That green workflow did not mean the image experiment had succeeded.

## Current repair

The external image source has now been switched to NASA's official Apollo 8 Earthrise JPEG, credited to NASA/Bill Anders. The Phase 6 decoder now supports JPEG via pinned Pillow 11.1.0 while retaining the standard-library PNG decoder. A deterministic JPEG feature-extraction test was added, and the Phase 6 and repository-wide CI workflows install the pinned dependency.

**The NASA-backed rerun is pending CI verification. Do not treat the experiment as complete until the latest PR-head workflow report records `NATURAL_IMAGE_MEASURED`, includes the NASA asset SHA-256 and dimensions, and reports all eight strategy results.**

The external corpus remains Wikidata-only and machine-labelled. Its statements are not independently fact-checked. The task is exact structured-ID retrieval, not natural-language understanding or semantic image recognition.
