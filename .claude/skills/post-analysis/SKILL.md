---
name: post-analysis
description: Analysiert einen einzelnen gespeicherten LinkedIn-Post (Text + Bild) und schreibt das Ergebnis als JSON nach data/analysis/. Wird von linkedin-sync für jeden Post aufgerufen.
---

# Post-Analyse

## Eingabe
Ein Post aus `li_insights pending` bzw. `data/posts/<activity_id>.json`:
`activity_id, url, author, text, images, local_images, posted_at, saved_at`.

## Vorgehen
1. Text lesen.
2. **Bild ansehen:** jedes Bild aus `local_images` mit dem Read-Tool öffnen (Pfad = `<Vault>/<local_image>`, Vault aus `.env` VAULT_PATH). Kein Bild → `image_summary` leer lassen.
3. **Themen vergeben (max. 5):**
   - **Jede Technologie, jedes Protokoll und jedes Konzept, das im Titel oder in der Kernaussage vorkommt, MUSS ein Thema sein** – auch wenn es noch nicht in `config/topics.yaml` steht. Bei Vergleichen ("A vs B") beide Seiten.
   - Bekannte Themen mit dem kanonischen Namen aus `topics.yaml` angeben (Synonyme werden automatisch abgebildet).
   - Fehlt ein Thema in `topics.yaml`: trotzdem vergeben (wird im Vault als `status: vorschlag` markiert) und im Bericht an den Nutzer zur Aufnahme vorschlagen, mit passendem Oberthema.
   - Ergänzend 1 übergeordnetes Thema (z. B. KI-Agenten) für die Einordnung.
   - **Selbstkontrolle:** Titel lesen – steckt dort ein Begriff, der nicht in `topics` steht? Dann ergänzen.
4. **Aktualität** mit dem Skill **tech-currency-check** bewerten.
5. JSON schreiben nach `data/analysis/<activity_id>.json`.

## Ausgabeschema (alle Texte auf Deutsch)

```json
{
  "activity_id": "…",
  "title": "Prägnanter Titel, max. 60 Zeichen, keine Sonderzeichen wie : ? /",
  "summary": "2–4 Sätze: Worum geht es im Post (Text)?",
  "image_summary": "1–2 Sätze: Was zeigt das Bild, welche Information trägt es zusätzlich?",
  "key_message": "1 Satz: Die Kernaussage bzw. These des Autors.",
  "learnings": ["2–4 konkrete, umsetzbare Punkte – was sollte der Nutzer daraus mitnehmen?"],
  "topics": ["RAG", "KI-Agenten"],
  "currency_status": "aktuell | teilweise-veraltet | veraltet | unklar",
  "currency_note": "1–2 Sätze Begründung",
  "successor": "Name der neueren Architektur/Anwendung oder leer",
  "sources": ["URLs, die die Aktualitätsbewertung belegen"]
}
```

## Qualitätsregeln
- Learnings sind Handlungen oder Einsichten, keine Wiederholung der Zusammenfassung.
- Bezug zum Kontext des Nutzers herstellen, wo es passt (Interessen/Projekte aus `config/profile.md`, falls vorhanden).
- Marketing/Selbstdarstellung im Post nüchtern einordnen statt übernehmen.
- Nichts erfinden: Was weder Text noch Bild hergeben, bleibt leer.
