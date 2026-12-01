---
name: tech-currency-check
description: Checks whether the architecture, tool or method from a LinkedIn post is still current or whether a newer approach exists. Part of post-analysis.
---

# Currency check

## When to check
- **Technical content** (framework, model, architecture, API, method) → check.
- **Non-technical** (career, leadership, opinion) → `currency_status: "current"`, no search, `currency_note` empty.

## Steps (max. 2 web searches per post)
1. Name the core technology + the post's claim in one sentence. Take the publication date (`posted_at`) into account.
2. Search, e.g. `"<technology> deprecated OR successor <current year>"` or `"<technology> vs <obvious alternative>"`.
3. Classify:
   | Status | Criterion |
   |---|---|
   | current | the approach is still state of the art / recommended |
   | partially-outdated | the core idea holds, but the tool/API/version was replaced |
   | outdated | officially superseded, deprecated or clearly obsolete |
   | unclear | no reliable source found |
4. `successor` = concrete name of the newer approach (only if backed by a source).
5. **Every rating except "current without search" needs at least one source** in `sources` (official docs/changelogs before blog posts).

## Don't
- Do not rate "outdated" just because the post is older.
- Do not invent sources; when in doubt use `unclear`.
