"""Zeigt, welche DMA-Snapshot-Domains schon bereitstehen.

Aufruf:
  python -X utf8 scripts/probe_dma.py              # nur die für das Projekt relevanten Domains (schnell)
  python -X utf8 scripts/probe_dma.py --all        # alle dokumentierten Domains (~1 Min.)
  python -X utf8 scripts/probe_dma.py INBOX SKILLS # bestimmte Domains
"""
import sys
import urllib.error

from _common import dma_get

RELEVANT = ["ACTOR_SAVE_ITEM", "ALL_LIKES", "ALL_COMMENTS", "MEMBER_SHARE_INFO", "INSTANT_REPOSTS", "RICH_MEDIA"]
ALL = RELEVANT + [
    "ADS_CLICKED", "MEMBER_FOLLOWING", "LOGIN", "SEARCHES", "INFERENCE_TAKEOUT", "CONTACTS", "EVENTS", "RECEIPTS",
    "AD_TARGETING", "REGISTRATION", "REVIEWS", "ARTICLES", "PATENTS", "GROUPS", "COMPANY_FOLLOWS", "INVITATIONS",
    "PHONE_NUMBERS", "CONNECTIONS", "EMAIL_ADDRESSES", "JOB_POSTINGS", "JOB_APPLICATIONS", "JOB_SEEKER_PREFERENCES",
    "LEARNING", "INBOX", "SAVED_JOBS", "SAVED_JOB_ALERTS", "PROFILE", "SKILLS", "POSITIONS", "EDUCATION",
    "TEST_SCORES", "CAUSES_YOU_CARE_ABOUT", "PUBLICATIONS", "PROJECTS", "ORGANIZATIONS", "LANGUAGES", "HONORS",
    "COURSES", "CERTIFICATIONS", "RECOMMENDATIONS", "ENDORSEMENTS", "ALL_VOTES", "PROFILE_SUMMARY",
    "RECEIPTS_LBP", "TRUSTED_GRAPH", "VOLUNTEERING_EXPERIENCES", "ACCOUNT_HISTORY", "PREMIUM_NOTES",
]


def status(domain: str) -> str:
    """Nur Seite 0 abfragen – reicht, um 'bereit' von 'noch nicht verarbeitet' zu unterscheiden."""
    try:
        data = dma_get(f"memberSnapshotData?q=criteria&domain={domain}&start=0")
    except urllib.error.HTTPError as e:
        return "⏳ noch nicht da" if e.code == 404 else f"❌ HTTP {e.code}"
    n = sum(len(el.get("snapshotData", [])) for el in data.get("elements", []))
    more = " (+ weitere Seiten)" if data.get("paging", {}).get("total", 0) > 1 else ""
    return f"✅ bereit – {n} Einträge auf Seite 1{more}"


def main() -> None:
    args = sys.argv[1:]
    domains = ALL if args == ["--all"] else (args or RELEVANT)
    for domain in domains:
        print(f"{domain:28s} {status(domain)}", flush=True)


if __name__ == "__main__":
    main()
