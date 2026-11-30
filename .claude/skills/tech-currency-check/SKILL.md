---
name: tech-currency-check
description: Prüft, ob die Architektur, das Tool oder die Methode aus einem LinkedIn-Post noch aktuell ist oder ob es einen neueren Ansatz gibt. Teil von post-analysis.
---

# Aktualitätsprüfung

## Wann prüfen
- **Technischer Inhalt** (Framework, Modell, Architektur, API, Methode) → prüfen.
- **Nicht-technisch** (Karriere, Leadership, Meinung) → `currency_status: "aktuell"`, keine Suche, `currency_note` leer.

## Vorgehen (max. 2 Websuchen pro Post)
1. Kerntechnologie + Behauptung des Posts in einem Satz benennen. Veröffentlichungsdatum (`posted_at`) beachten.
2. Suche, z. B. `"<Technologie> deprecated OR successor <aktuelles Jahr>"` oder `"<Technologie> vs <naheliegende Alternative>"`.
3. Einordnen:
   | Status | Kriterium |
   |---|---|
   | aktuell | Ansatz ist weiterhin Stand der Technik / empfohlen |
   | teilweise-veraltet | Kernidee gilt, aber Tool/API/Version wurde ersetzt |
   | veraltet | offiziell abgelöst, deprecated oder klar überholt |
   | unklar | keine belastbare Quelle gefunden |
4. `successor` = konkreter Name des neueren Ansatzes (nur wenn belegt).
5. **Jede Einstufung außer "aktuell ohne Suche" braucht mindestens eine Quelle** in `sources` (offizielle Doku/Changelog vor Blogposts).

## Nicht tun
- Kein "veraltet" nur weil der Post älter ist.
- Keine Quelle erfinden; im Zweifel `unklar`.
