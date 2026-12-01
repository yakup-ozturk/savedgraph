"""Shows which DMA snapshot domains are already available.

Usage:
  python -X utf8 scripts/probe_dma.py              # only the domains relevant for this project (fast)
  python -X utf8 scripts/probe_dma.py --all        # all documented domains (~1 min)
  python -X utf8 scripts/probe_dma.py INBOX SKILLS # specific domains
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
    """Only query page 0 – enough to tell 'ready' from 'not processed yet'."""
    try:
        data = dma_get(f"memberSnapshotData?q=criteria&domain={domain}&start=0")
    except urllib.error.HTTPError as e:
        return "⏳ not available yet" if e.code == 404 else f"❌ HTTP {e.code}"
    n = sum(len(el.get("snapshotData", [])) for el in data.get("elements", []))
    more = " (+ more pages)" if data.get("paging", {}).get("total", 0) > 1 else ""
    return f"✅ ready – {n} entries on page 1{more}"


def main() -> None:
    args = sys.argv[1:]
    domains = ALL if args == ["--all"] else (args or RELEVANT)
    for domain in domains:
        print(f"{domain:28s} {status(domain)}", flush=True)


if __name__ == "__main__":
    main()
