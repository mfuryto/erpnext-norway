# Kjerneoppsett og norske tillegg

ERPNext-kjernen er førstevalget. Tabellen beskriver hva som brukes fra kjernen
og hva den norske appen tilfører. Tidligere innledende evaluering er bevart i
[historikken](handover-history.md); dens restanser er ikke dagens plan.
Se [gjeldende overlevering](handover.md) for kvalifisert omfang og faktisk
server-/leverandøraksept. Grønn CI er ikke generell norsk regnskapsgodkjenning.

## Foretaksoppsett

Bruk faktiske foretaksopplysninger privat i ERPNext. Velg Norway, NOK,
Europe/Oslo og riktig regnskapsår. Ikke importer evalueringsdata på serveren.
Åpningsdato, åpningsbalanse og eventuelle tidligere dokumentnumre må vurderes
før ordinære bilag. Eksisterende data og native kontokort beholdes.

MVA-status og eventuell virkningsdato velges uttrykkelig. Planlagt registrering
er ikke registrering. Ikke-registrerte får ingen automatisk utgående MVA,
fradragsføring eller MVA-merking; utenlandskjøp kan likevel ha egen behandling.
Den norske kontoplanen er en ordinær mal ved oppretting. Native CSV-import
avviser utskifting etter at foretaket har bokførte transaksjoner.

## Kjernevalg og avgrensning

| Område | Eksisterende kjerne | Norsk tillegg og videre aksept |
| --- | --- | --- |
| Foretak, valuta og år | Company, Fiscal Year og oppstartsveileder | Native felt for MVA-status/virkningsdato. Faktiske foretaksdata og åpning settes av brukeren. |
| Kontoplan | Native kontooppretting og Chart of Accounts Importer | Norsk mal med 745 kontonumre, riktige standardkontoer og bevarte senere valg. [Oppsett og kilde](norwegian-chart.md). |
| Salg, kjøp og bank | Faktura, retur, Payment Entry, Bank Transaction og reconcile_vouchers | Ingen ny fakturaflate eller avstemmingsmotor. [Samlet prøve](accounting-acceptance.md) følger samme bilag til rapporter og gjenoppretting. |
| MVA | Item Tax Template, avgiftsrader, Item Wise Tax Detail og ordinære bilag | Daterte norske behandlingsvalg, fradrag, import/eksport, avstemt [MVA-grunnlag](vat-plan.md) og oppgjør. Portalinnsending utføres av brukeren. |
| Nummer | Document Naming Rule og native transaksjonelle tellere | Bevaring av bokførte/kansellerte dokumenter og vern mot omdøping; native kladdsletting og ingen ekstra nummerseriemotor. |
| Dokumentbevaring | Native filer, tilgang og protect_attached_files | Vern mot påviste frakoblings-/overskrivingsgap. Private PDF-originaler fra native utskrift bevares. [Dokumentomfang](sales-documents.md). |
| Dokument-/skjermspråk | Native oversettelser, Print Format, språkvalg og Desk | Målrettet bokmålskatalog, nb/en-dokumenter og dokumenterte navigasjonsgap. [Språkdekning](language.md), ikke løfte om at alle moduler er fullstendig oversatt. |
| Kunde/leverandør | Native navngiving og partskontoer | Nummer-/visningsnavn holdes fra hverandre; ingen parallelt kunderegister. |
| Rettigheter | Native roller, User Permission og private filer | Vanlig eier prøves med foretaksavgrensning. Faktiske brukerrettigheter må vurderes på serveren. |
| Moduler | Native moduler og brukerpreferanser | Standardoppsettet beholdes; tidligere norsk modulskjuling tilbakeføres uten å overta senere uttrykkelige valg. [Moduloppsett](module-defaults.md). |
| SAF-T | Hovedbok, masterregistre og kildebilag | Norsk [SAF-T-eksport](saft.md) leser disse kildene og avstemmer beløp; ingen alternativ hovedbok. |
| ENK/årsslutt | Asset, avskrivningsbilag, resultat/balanse, Period Closing Voucher og Accounting Period | [Norske skattesaldi og årsgrunnlag](enk-tax-basis.md) for 2026 og [avgrenset 2027-beregning](enk-2027.md); offisiell 2027-postliste avventes. Ingen full personlig skattemelding. |
| EHF | Ordinær faktura/kreditnota, betalings-/adressefelt og native PDF | Eksisterende EDocument-generator og [Recommand-transport](ehf.md). Faktisk produksjon/utenlandsk innlesing kvalifiseres særskilt. |

## Gjentakbare prøver

`tests/runtime-core-accounting.py` kvalifiserer importør og vanlig eierflyt på
den låste kjernen, både uten app og med norsk app. Den samme prøven brukes i
et separat syntetisk foretak for den samlede regnskapskontrollen.
`tests/runtime-smoke.sh` inkluderer originale kilde-/GL-ID-er, bankkoblinger,
rapportgrunnlag, native PDF, WebSocket, backup, gjenoppretting og migrering.

Ingen ekstra kontrollside, historikkregister eller parallell hovedbok kreves.
Kontroller på brukerens server og hos faktisk mottaker er fortsatt egne
akseptpunkter; Codex kjører bare de isolerte prøvene i arbeidsmiljøet.

## Kjernereferanser

- [Company](https://docs.frappe.io/erpnext/company-setup)
- [Chart of Accounts](https://docs.frappe.io/erpnext/chart-of-accounts)
- [Document Naming Settings](https://docs.frappe.io/erpnext/document-naming-settings)

Testene mot prosjektets låste versjon avgjør faktisk oppførsel. Dokumentasjonen
er en referanse, ikke en erstatning for å prøve funksjonen før ny kode vurderes.
