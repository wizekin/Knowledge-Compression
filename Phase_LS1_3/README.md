# LS-1.3 — Grammatical Roles and Compositional Context

## Research question

Does adding explicit grammatical-role hypotheses improve contextual sense ranking beyond LS-1.2's unweighted sentence-wide lexical overlap?

## Method

LS-1.3 introduces a deterministic, rule-based shallow role analyzer. It uses LS-1 lexical POS candidates and local word order to propose:
- subject candidates (nearest pre-verbal noun-phrase head);
- predicate candidates (lexicon-supported verbs);
- direct-object candidates (nearest post-verbal noun-phrase head before a preposition/next verb);
- prepositional objects and preceding noun modifiers;
- simple copular complements.

It retains role ambiguity and records the exact rule used. Predicate frames link candidate subject and object token indices.

The contextual scorer compares each candidate sense's gloss and same-synset member terms with other sentence tokens. Matches are weighted by their proposed role: predicate 3, subject/direct object/prepositional object/complement 2, noun modifier/other context 1. These are explicit heuristic weights, not learned values or probabilities. A nonzero score and one-point lead are required; otherwise it abstains.

## Why this is only an initial investigation

This is not a dependency parser or a full compositional semantic model. It is a shallow finite-pattern hypothesis generator. It does not robustly handle passive voice, coordination, relative clauses, nested clauses, long-distance dependencies, ellipsis, complex noun phrases or semantic role alternations. It does not resolve who-did-what-to-whom in general. WordNet gloss/member overlap remains the semantic compatibility signal.

## Evaluation plan

Seven deterministic fixture tests check subject, direct object, prepositional object, noun modifier, role-weighted sense ranking, abstention and source spans/determinism. These tests establish behavior on designed fixtures only.

A meaningful comparison must next run LS-1.2 and LS-1.3 over the same frozen, licensed, machine-readable sense-labelled corpus, with no human annotation. Report coverage, abstention, accuracy on the automatically labelled subset, and errors by grammatical construction. If a reliable corpus cannot be used, report only conformance and do not claim accuracy improvement.

## Machine-labelled benchmark result

The frozen LS benchmark comparison does **not** show an accuracy improvement from the current role-weighted heuristic. On the 298 benchmark instances where LS-1.3 emitted a role-weighted selection, its top-ranked sense matched the machine gold label in **168/298 (56.4%)**. The most-frequent-sense baseline, evaluated on those same 298 selected instances, matched **202/298 (67.8%)**. Role weighting is therefore **11.4 percentage points lower** on this subset.

This is a negative result for the current heuristic, not evidence that grammatical roles are unhelpful in principle. The system's role assignments are shallow hypotheses, and the benchmark's automatically labelled subset has its own scope limitations. The current scorer must not be described as outperforming the MFS baseline. The result is preserved as a regression check so future changes cannot silently erase or misstate this finding.

## Project connection

Role-labelled predicate frames and sense-linked context evidence provide typed relational structures that may later be transformed into mathematical patterns and evaluated as visual carriers. LS-1.3 does not encode text into natural images, decode image semantics, or establish visual usefulness.

## Safety against overinterpretation

Role assignments are hypotheses, not facts. A role-aware sense ranking must not be promoted to a canonical knowledge claim without a separately validated source mapping and relation structure.
