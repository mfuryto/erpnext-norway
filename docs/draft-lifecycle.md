# Kladder bruker ERPNexts standardflyt

Brukeren har bestilt at salgsfakturakladder skal kunne slettes på vanlig måte.
Den tidligere appregelen blokkerte alle lagrede Sales Invoice, også docstatus 0,
fordi kjernen tildeler nummer ved lagring. Dette var strengere enn den ønskede
kladdflyten. Fra app 0.4.45 skal sletting av kladder delegeres til kjernen.
Ingen ny kladdstatus, nummerseriemotor, slettelogg eller arkivtabell innføres.

- Faktura- og kreditnotakladder følger native rettigheter, koblingskontroll,
  vedleggshåndtering og Deleted Document. Native tellerbehandling beholdes.
- Bokførte og kansellerte dokumenter og originalvedlegg beholder vernet.
  For kansellerte regnskapsbilag brukes kjernens Immutable Ledger-vern når det
  er aktivt; appen dekker fortsatt av-tilstanden.
- Kansellering gjelder innsendte dokumenter. En kladd trenger ikke bokføres
  for å kunne slettes. Vanlig lagring/redigering og kassering er forskjellige handlinger.
- En slettet kladd kan etterlate et hull i nummerserien. Appen fyller ikke hull,
  nullstiller ikke telleren og overtar ikke kjernens slettelogg.

Den samme slettesperren gjaldt kreditnotakladder, fordi de også er Sales Invoice.
Andre regnskapskladder og tilbud hadde allerede native sletting. Fra 0.4.46
fjernes også appens lås på kladdens foretak/returtype og forbudet mot native
amendment. Kjernens feltvalg, kontokontroll og dokumentstatus gjelder; et allerede
tildelt kladdnummer endres ikke ved endret returtype. Bruk neste ordinære dokument
hvis du ønsker F/K-prefiks som samsvarer med et nytt typevalg.

Native Document Naming Settings kan bruke automatisk endringssuffiks eller
«Default Naming» med neste ordinære nummer. Appen endrer ikke dette valget.
Kansellert original og amended_from-koblingen beholdes. En utsendt feilfaktura
korrigeres med kreditnota; amendment er ikke en erstatning for dette.
Vern mot manuell omdøping/import av fakturanummer og overstyring av brukte
fakturaserier beholdes. Tilbud/kunder/leverandører følger native serieoppsett.
Se [gjennomgangen av sperrer](guard-review.md).
Vedleggsvern på bokførte/kansellerte dokumenter gjelder fortsatt når samme
filinnhold er delt med en kladd.

Den native appprøven dekker vanlig eier og Desk-API, faktura-/kreditnotakladder,
vedlegg og delt originalinnhold, tilgangsavvisning, slettelogg og uendret
nummerering av gjenværende dokumenter. Bokførte/kansellerte fakturaer og
kansellerte bilag prøves fortsatt med Immutable Ledger både på og av.
Dette er teknisk kvalifisering av kladdflyten, ikke en generell påstand om
regnskapsmessig produksjonsaksept.
