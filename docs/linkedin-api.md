# LinkedIn-API freischalten

Die normalen LinkedIn-APIs geben gespeicherte Posts **nicht** heraus. Der einzige offizielle Weg ist die **Member Data Portability API**. LinkedIn stellt sie wegen des EU Digital Markets Act (DMA) bereit, und zwar nur für Mitglieder in **EU/EWR und der Schweiz**. Für den Eigengebrauch ist sie *self-serve*, also ohne Prüfung durch LinkedIn freischaltbar.

## 1. App anlegen

Im [LinkedIn Developer Portal](https://www.linkedin.com/developers/apps) auf **Create app** klicken. Als LinkedIn-Page die Standardseite **„Member Data Portability (Member) Default Company“** wählen. Nur mit dieser Seite lässt sich das Produkt in Schritt 2 anfordern.

## 2. Produkt anfordern

In der App unter **Products** das Produkt **Member Data Portability API (Member)** wählen, auf *Request access* klicken und die Bedingungen akzeptieren. Der Zugriff wird danach direkt gewährt.

## 3. Token erzeugen

Mit dem [OAuth Token Generator](https://www.linkedin.com/developers/tools/oauth/token-generator) die App auswählen, den Scope **`r_dma_portability_self_serve`** anhaken und zustimmen. Den Token in `.env` als `LI_ACCESS_TOKEN` eintragen.

- Member-Tokens laufen ab (bei LinkedIn typischerweise nach 60 Tagen). Danach einfach einen neuen erzeugen.
- Die Scope-Bezeichnung ist in LinkedIns Dokumentation nicht einheitlich (`r_dma_portability_self_serve` bzw. `r_dma_portability_member`). Maßgeblich ist, was der Token Generator für deine App anbietet.

## 4. Auf die Datenaufbereitung warten

Nach der ersten Zustimmung bereitet LinkedIn deine historischen Daten auf. Bis das fertig ist, antwortet die API mit `404 No data found`. Den Stand prüft:

```bash
python -X utf8 scripts/probe_dma.py
```

Sobald `ACTOR_SAVE_ITEM ✅ bereit` erscheint, kann es losgehen.

---

## On behalf of (OBO): wie der Zugriff funktioniert

![OBO-Ablauf](../assets/obo-flow.svg)

Die App hat **keine eigenen Rechte** auf LinkedIn-Daten. Sie handelt ausschließlich **im Auftrag eines Mitglieds**, das ausdrücklich zugestimmt hat, und sieht nur dessen Daten (OAuth 2.0, 3-legged).

- **Der Token ist der Auftrag.** Er verbindet *ein* Mitglied mit *einer* App und *einem* Scope. Wer ihn besitzt, liest die Daten dieses Mitglieds. Deshalb gehört er nur in `.env`.
- **Self-Serve (Member) oder 3rd Party:** Im Self-Serve-Modus bist du Entwickler und Mitglied zugleich. Eine App, die Daten *anderer* Mitglieder abrufen soll, braucht das Produkt *Member Data Portability API (3rd Party)*, und das setzt ein Review durch LinkedIn voraus.
- **Nur Lesen:** Es wird nichts gepostet, geliked oder verändert.
- **Widerruf:** Die Zustimmung lässt sich jederzeit in den LinkedIn-Einstellungen zurückziehen. Danach ist der Token wertlos.

---

## Technische Details (erprobt)

| | |
|---|---|
| Endpoint | `GET https://api.linkedin.com/rest/memberSnapshotData?q=criteria&domain=ACTOR_SAVE_ITEM&start=<n>` |
| Header | `Authorization: Bearer <token>`, `LinkedIn-Version: 202312` (andere Versionen liefern `426`) |
| Antwortzeile | `{"savedItem": "<Post-URL>", "CreatedTime": "2026-11-15 14:01:54"}` |
| Paging | `start` = Seitenindex; `404 No data found` = Seitenende |
| Changelog | `memberChangeLogs` hält Ereignisse nur **28 Tage** (`scripts/fetch_changelog.py`) |

### Warum zusätzlich die öffentliche Post-Ansicht?

Die API liefert **nur die URL und das Speicherdatum**, keinen Text, keinen Autor und keine Bilder. `li_content` liest diese Angaben deshalb aus der **öffentlichen, nicht eingeloggten Ansicht** des Posts (strukturierte Metadaten `JSON-LD` bzw. `og:`):

- kein Login, keine Cookies,
- 5–10 Sekunden Pause zwischen Abrufen, standardmäßig höchstens 10 neue Posts pro Runde,
- Posts, die nicht öffentlich sind, werden als `failed` markiert.

Das Veröffentlichungsdatum wird aus der Activity-ID berechnet: Die oberen 41 Bit einer LinkedIn-ID sind ein Zeitstempel in Millisekunden.

## Quellen

- [Member Data Portability (Member)](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/member-data-portability-member)
- [Member Snapshot API](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/shared/member-snapshot-api)
- [Member Changelog API](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/shared/member-changelog-api)
- [LinkedIn-Hilfe: Member portability APIs](https://www.linkedin.com/help/linkedin/answer/a6214075)
