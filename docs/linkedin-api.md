# Enabling the LinkedIn API

LinkedIn's regular APIs do **not** expose saved posts. The only official way is the **Member Data Portability API**, which LinkedIn provides because of the EU Digital Markets Act (DMA) – for members located in the **EU/EEA and Switzerland**. For personal use it is *self-serve*: no review by LinkedIn is required.

## 1. Create an app

In the [LinkedIn Developer Portal](https://www.linkedin.com/developers/apps) click **Create app**. As the LinkedIn Page, select the default page **"Member Data Portability (Member) Default Company"** – only with this page can you request the product in step 2.

## 2. Request the product

In your app go to **Products**, choose **Member Data Portability API (Member)**, click *Request access* and accept the terms. Access is granted right away.

## 3. Generate a token

Open the [OAuth Token Generator](https://www.linkedin.com/developers/tools/oauth/token-generator), select your app, tick the scope **`r_dma_portability_self_serve`** and give your consent. Put the token into `.env` as `LI_ACCESS_TOKEN`.

- Member tokens expire (at LinkedIn typically after 60 days) – then simply generate a new one.
- LinkedIn's documentation is not consistent about the scope name (`r_dma_portability_self_serve` vs. `r_dma_portability_member`). What counts is what the Token Generator offers for your app.

## 4. Wait for the data to be processed

After your first consent LinkedIn processes your historical data. Until then the API answers with `404 No data found`. Check the status with:

```bash
python -X utf8 scripts/probe_dma.py
```

Once `ACTOR_SAVE_ITEM ✅ ready` shows up, you are good to go.

---

## On behalf of (OBO): how access works

![OBO flow](../assets/obo-flow.svg)

The app has **no rights of its own** on LinkedIn data. It acts exclusively **on behalf of a member** who has explicitly consented, and only sees that member's data (OAuth 2.0, 3-legged).

- **The token is the mandate.** It binds *one* member to *one* app and *one* scope. Whoever holds it can read that member's data – which is why it only lives in `.env`.
- **Self-serve (Member) vs. 3rd party:** in self-serve mode you are developer and member at the same time. An app that should read data of *other* members needs the product *Member Data Portability API (3rd Party)*, which requires a review by LinkedIn.
- **Read-only:** nothing is posted, liked or changed.
- **Revocation:** consent can be withdrawn at any time in your LinkedIn settings – the token then becomes worthless.

---

## Technical details (verified)

| | |
|---|---|
| Endpoint | `GET https://api.linkedin.com/rest/memberSnapshotData?q=criteria&domain=ACTOR_SAVE_ITEM&start=<n>` |
| Headers | `Authorization: Bearer <token>`, `LinkedIn-Version: 202312` (other versions return `426`) |
| Response row | `{"savedItem": "<post URL>", "CreatedTime": "2026-11-15 14:01:54"}` |
| Paging | `start` = page index; `404 No data found` = end of pages |
| Changelog | `memberChangeLogs` keeps events for **28 days** only (`scripts/fetch_changelog.py`) |

### Why the public post view as well?

The API returns **only the URL and the save date** – no text, no author, no images. `li_content` therefore reads them from the **public, logged-out view** of the post (structured metadata `JSON-LD` / `og:`):

- no login, no cookies,
- a 5–10 second pause between fetches, at most 10 new posts per round by default,
- posts that are not public are marked as `failed`.

The publication date is computed from the activity ID: the upper 41 bits of a LinkedIn ID are a timestamp in milliseconds.

## Sources

- [Member Data Portability (Member)](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/member-data-portability-member)
- [Member Snapshot API](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/shared/member-snapshot-api)
- [Member Changelog API](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/shared/member-changelog-api)
- [LinkedIn Help: Member portability APIs](https://www.linkedin.com/help/linkedin/answer/a6214075)
