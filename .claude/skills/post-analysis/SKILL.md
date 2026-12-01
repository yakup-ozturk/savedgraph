---
name: post-analysis
description: Analyzes a single saved LinkedIn post (text + image) and writes the result as JSON to data/analysis/. Called by linkedin-sync for every post.
---

# Post analysis

## Input
A post from `li_insights pending` or `data/posts/<activity_id>.json`:
`activity_id, url, author, text, images, local_images, posted_at, saved_at`.

## Steps
1. Read the text.
2. **Look at the image:** open every image from `local_images` with the Read tool (path = `<vault>/<local_image>`, vault from `.env` VAULT_PATH). No image → leave `image_summary` empty.
3. **Assign topics (max. 5):**
   - **Every technology, protocol and concept that appears in the title or the key message MUST be a topic** – even if it is not yet in `config/topics.yaml`. For comparisons ("A vs B") use both sides.
   - Use the canonical name from `topics.yaml` for known topics (aliases are mapped automatically).
   - If a topic is missing from `topics.yaml`: assign it anyway (it is marked `status: proposed` in the vault) and propose it to the user in the report, with a suitable parent topic.
   - Additionally 1 broader topic (e.g. AI Agents) for context.
   - **Self-check:** read the title – does it contain a term that is not in `topics`? Then add it.
4. Rate **currency** with the **tech-currency-check** skill.
5. Write the JSON to `data/analysis/<activity_id>.json`.

## Output schema (all texts in the language given in the prompt, default English)

```json
{
  "activity_id": "…",
  "title": "Concise title, max. 60 characters, no special characters like : ? /",
  "summary": "2–4 sentences: what is the post (text) about?",
  "image_summary": "1–2 sentences: what does the image show, what extra information does it carry?",
  "key_message": "1 sentence: the author's key message or thesis.",
  "learnings": ["2–4 concrete, actionable points – what should the user take away?"],
  "topics": ["RAG", "AI Agents"],
  "currency_status": "current | partially-outdated | outdated | unclear",
  "currency_note": "1–2 sentences of reasoning",
  "successor": "Name of the newer architecture/tool or empty",
  "sources": ["URLs supporting the currency rating"]
}
```

## Quality rules
- Learnings are actions or insights, not a repetition of the summary.
- Relate to the user's context where it fits (interests/projects from `config/profile.md`, if present).
- Put marketing/self-promotion in the post into sober perspective instead of adopting it.
- Do not invent anything: what neither text nor image provides stays empty.
