# Gjennomgang av gjenbruk av ERPNext-kjernen

Gjennomgått 24. oktober 2026 mot ERPNext 16.51.1 / Frappe 16.52.0 i det
låste imaget. Omfanget er den leverte norske appen til og med 0.4.4,
kontoplandata, modulovergangen og bygge-/driftsskriptene. Korrigeringen i 0.4.5
er beskrevet nedenfor. Dette er en gjennomgang av funksjonsgjenbruk, ikke en
ny regnskapsmessig godkjenning av hele produktet eller MVA-planen.

## Konkret overlapp som er rettet

ERPNext har allerede `add_taxes_from_tax_template(child_item, parent_doc,
db_insert=False)` i `erpnext.controllers.accounts_controller`. Funksjonen
legger til en manglende avgiftskonto på et dokument uten å lagre en egen rad i
databasen. Den følger **Automatically add Taxes and Charges from Item Tax
Template** i Accounts Settings, som er på som standard. Appen opprettet også
disse ordinære radene selv. Det var unødvendig overlapp.

App 0.4.5 bruker nå denne kjernefunksjonen. Tilpasningen velger riktig side
av den delte norske vareavgiftsmalen (salg eller kjøp), og setter norske
beskrivelser, fradrags-/verdsettingsmetadata og valgt grunnlag på kjernens rad.
Satser og beløp beregnes fortsatt av kjernen fra den ordinære vareavgiftsmalen.
Ingen global innstilling slås på for å tvinge gjennom automatikk.

Kjernen finner eksisterende rader etter **konto**, mens MVA på både vare og
frakt kan kreve flere **grunnlag på samme konto**. Bare en slik ekstra rad
legges fortsatt til av appen når kontoen allerede finnes. Appen skal heller
ikke gjøre dette dersom brukeren har slått av den native automatikken. Da må
de nødvendige radene angis eksplisitt, eller standardinnstillingen aktiveres.
Manglende rader skal avvises fremfor at leverandørens fakturabeløp blir for lavt.

Prøvene dekker blandet 25/15/12 %-salg og kjøp med 60/0 % fradrag, både med
standardautomatikk og med denne avslått og eksplisitte rader. Eksisterende
frakt-, retur-, lager-, driftsmiddel- og nettleserprøver dekker adapterens
øvrige grunnlags-/fordelingskrav.

## Gjennomgått levert funksjonalitet

| Område / appkode | Eksisterende funksjon som brukes | Gjenværende tillegg og begrunnelse |
| --- | --- | --- |
| Kontoplan: `chart.py`, byggedata | `create_charts`, native malvalg/trevisning og Company-defaults | 745 norske kontokoder/navn er data. Kjernen søker maler i sin egen mappe og eksponerer ikke en ekstern malprovider. Referanse til datafil og smal Company-utvidelse sender data til kjernen; ingen egen kontoimportør. |
| Nummerering: `numbering.py`, `setup.py` | Document Naming Rule, native teller og transaksjonell radlås | Ingen egen teller. Fra 0.4.45 brukes native sletting av faktura-/kreditnotakladder. Fra 0.4.46 brukes også native kladdredigering og amendment/Document Naming Settings. Bare fakturaserier beholder vern mot manuell nummeroverstyring; andre serier følger native administratorrettigheter. Se [sperregjennomgangen](guard-review.md). |
| Vedlegg: `preservation.py` | File, privat tilgang og `protect_attached_files` via Property Setter | Kjernen verner innsendte vedlegg mot sletting. Tillegget dekker kansellerte bilag, frakobling og endring/overskriving som standardegenskapen ikke dekker. Utvidelsen delegerer filskriving til kjernen. |
| Språk: `translations/nb.csv`, `tax_names.py` | Native oversettelseskatalog, oversettelseskontekst og lenkeoppdaterende `rename_doc` | Oversettelsesdata og retting av eksakte seednavn. Ingen egen oversettelsesmotor eller tekstbytte i DOM. Eksplisitte brukerdefinerte navn beholdes. |
| Salgsdokumenter: `printing.py`, Jinja-mal | Print Format, `get_print`, `save_file`, native språkfelt, formatering, avgiftsutskrift og bankvalg | Norsk/engelsk malinnhold og privat PDF ved innsending. Vanlig utskrift gjengir dagens opplysninger; den er ikke en bevart original ved innsending. Ingen ny filoppbevaring eller utskriftsmotor. |
| MVA-registrering: `vat.py`, `company.js` | Company.tax_id, Custom Field/Version og daterte Tax Rules | Norsk registreringsstatus, bekreftet virkningsdato og MVA-merke mangler i Company. Appen konfigurerer ordinære maler/regler og hindrer tidlig fradrag; ingen egen avgiftsberegning. |
| Satser, koder og fradrag: `vat_catalog.py`, `vat.js` | Item Tax Template, avgiftsrader, native kalkulator og vanlig linjemapping | Norske koder og et brukerbestemt fradragsprosentvalg mangler. Appen fordeler **satser** til native maler. Ordinær radoppretting er korrigert til kjernens funksjon i 0.4.5; særskilt grunnlag/metadata er adapterkode. |
| Kostnadskonto i vareavgiftsmal: `item_tax.py` | Native konto-/foretakskontroll og ordinær malvalidering | Kjernen godtar Expense Account, men avviser Cost of Goods Sold i Item Tax Template, selv om fakturarader og hovedbok godtar kontoen. Smal utvidelse tillater denne eksisterende kontotypen uten å endre kontoen eller erstatte beregning/postering. |
| Kreditnota: `vat_returns.py` | Native kreditnota, original linjereferanse, lagrede satser og Item Tax Template | Kjernens `get_item_tax_map` leser dagens mal, også når fakturaens mal er endret. Appen konfigurerer opprinnelige satser bare ved faktisk avvik. Kjernen beregner kreditnotaen; ingen egen retur-/avgiftsmotor. |
| Mottak, lager og driftsmidler: `vat_valuation.py` | Valuation and Total, Item Wise Tax Detail, Landed Cost Voucher, native GL/SLE/Asset og kansellering | Appen automatiserer valg av konto/grunnlag og fordeling av allerede beregnede beløp ved endret fradrag/delfakturering. Dette er egen adapterkode, inkludert kumulativ ørefordeling, ikke bare statiske innstillinger. Kjernen håndterer verdsetting og postering. |
| Frakt og returkilde: `vat_valuation.py`, `vat.js` | Native Total, Landed Cost Voucher, eksisterende faktura-/mottakslenker og Autocomplete | Valuation and Total på On Previous Row gir feil fordeling i prøvd flerlinjetilfelle. Native Total + LCV gir riktig resultat; adapteren automatiserer denne standardflyten. Native prisdifferanse på mottaket gjelder varepris og erstatter ikke denne MVA-fordelingen. Eksisterende returlinjefelt vises; ingen ny kildetabell. |
| MVA-spesifikasjon: norsk Script Report, `vat_journal.py` | Item Wise Tax Detail, fakturaer, Journal Entry, GL Entry og native periodelåser | Kjernen har salgs-/kjøpsregistre og andre lands MVA-rapporter, men ingen norsk kode-/spesifikasjonsrapport med denne dokumentperioden. VAT Audit Report er uttrykkelig begrenset til Sør-Afrika. Rapporten grupperer/avstemmer eksisterende posteringer og erstatter ingen hovedbok. Utland/import er fortsatt ikke samlet ferdig. |
| Oppgjør og betaling: `vat_settlement.py`, `vat_journal.js` | Journal Entry, native `get_outstanding`, bankbilag og Bank Reconciliation | Tillegget foreslår norske oppgjørskontoer og differanse fra det avstemte grunnlaget. Betalingsforslaget er et uspart standard bankbilag. Kjernens betalingsmapper for kunde/leverandør krever part/reskontro og kan ikke brukes direkte på partsløse MVA-kontoer 1640/2740. Ingen betalings-/reskontromotor er erstattet. |
| Melding/kvittering: `vat_evidence.py` | Privat File vedlagt Company | Metadata og bevaringsmerke knytter grunnlag, melding og kvittering til perioden, også ved nullmelding uten oppgjørsbilag. Ingen ny meldings-/historikktabell. Innlevering skjer fortsatt i portalen. |
| Modulvisning: `deploy/module-visibility.py` | Module Profile, User.block_modules og Property Setter | Engangstilbakeføring av appens tidligere skjuling etter brukerens korrigerte bestilling. Senere brukervalg beholdes. Ingen ny modulmeny eller automatisk skjuling. |
| Drift: Compose, Dockerfile og skripter | Låste standardimages, Docker Compose og native bench-konfigurasjon, backup, install-app, migrate og restore | Skriptene samordner stopp av skrivere, backup av eksisterende runtime-konfigurasjon og imagebytte. De implementerer ikke databasebackup eller migreringsmotor. Oppdatering er ikke ny installasjon; eldre overgangs-/klargjøringsskripter kjøres ikke i den normale oppdateringsblokken. |
| Repovern: hooks, rulesets og CI | Git/GitHub branch protection, PR og Actions | Konfigurasjon av eksisterende vern, to grener og låste avhengigheter. Ingen egen Git- eller godkjenningsmekanisme. |

## Kilder og etterprøving

Kildene er kode fra det låste kjørende testimaget, særlig disse oppstrømsfilene:

- ERPNext: `controllers/accounts_controller.py`, `controllers/buying_controller.py`,
  `controllers/sales_and_purchase_return.py`, `stock/get_item_details.py`,
  `accounts/doctype/item_tax_template/item_tax_template.py`,
  `stock/doctype/landed_cost_voucher/landed_cost_voucher.py`,
  `stock/doctype/purchase_receipt/purchase_receipt.py`,
  `accounts/doctype/journal_entry/journal_entry.py`,
  `accounts/doctype/payment_entry/payment_entry.py`,
  `accounts/doctype/bank_account/bank_account.py`,
  `accounts/doctype/account/chart_of_accounts/chart_of_accounts.py`,
  `setup/doctype/company/company.py` og `regional/report/vat_audit_report/`.
- Frappe: `model/naming.py`, `core/doctype/document_naming_rule/`,
  `core/doctype/file/file.py` og native dokument-/utskriftsfunksjoner.

De eksisterende isolerte prøvene er fordelt på `runtime-native-controls.py`,
`runtime-core-accounting.py`, `runtime-company-chart.py`, `runtime-app.py`,
språk-/dokumentprøvene og `runtime-vat-*.py` med tilhørende nettleserprøver.
Hele appprøven eksporterer og gjenoppretter native backup og sammenligner
posteringer, lenker og PDF-originaler etter migrering. Vertstestene dekker
oppdaterings-/backupfeil og bevaring av runtime-valg.

Se [native kontrollfunn](native-controls.md), [kontoplan](norwegian-chart.md),
[dokumenter](sales-documents.md), [MVA-planens dokumenterte gap](vat-plan.md)
og [lager-/fraktprøvene](vat-valuation.md) for regnskapsfasit og avgrensninger.
Driftsmidler i flerlinjefrakt, utenlandsflyter og resten av hovedplanen åpnes
ikke av denne gjennomgangen. Ingen funksjon skal implementeres videre før
relevant standardoppsett er prøvd og det gjenstående gapet er konkret beskrevet.

Direkte kontrollprøver under gjennomgangen bekreftet også:

- Kjernens uendrede Item Tax Template-validator avviser COGS; den smale
  utvidelsen tillater kontoen uten å endre kontotypen.
- VAT Audit Report avviser et norsk foretak med sin regionkontroll.
- Native kreditnotas avgiftskart leser den endrede satsen 12 %, som forklarer
  behovet for å bevare den opprinnelige 25 %-behandlingen.
- Direkte native Valuation and Total på det prøvde flerlinjefraktgrunnlaget
  gir 1 052,50 i lagerverdi mot forventet 1 105. Tillegget skal bruke native
  Total + LCV for dette tilfellet, ikke erstatte kjernens verdsettingsmetode.
- Sammenligning mot det låste grunnimaget viste identiske innholdshasher for
  4 856 ERPNext-filer og 3 105 Frappe-filer (Python, JavaScript, JSON, HTML,
  CSV og CSS). Appens ekstra malreferanse er en egen symlenke; ingen av
  disse eksisterende kjernefilene er endret.

Oppfølging ved ERPNext 16.52.1 / Frappe 16.53.0: native AccountsController
avviser nå sletting av kansellerte bilag med Immutable Ledger aktivert. Fra
app 0.4.7 brukes dette vernet direkte. Appvernet beholdes når innstillingen er
av og for kansellerte tilbud; filgapene består. Bokførte dokumenter bruker native slettesperre. Fra 0.4.45 følger kladder native sletting, se draft-lifecycle.md og core-update.md.

App 0.4.8 viderefører native omvendt avgift gjennom samme fradragsadapter som
innenlands. Tillegget konfigurerer 2704/2714, Add/Deduct og norske koder i
Item Tax Template; kjernen beregner og fører alle beløp. Script Report leser
kjøpsdetaljenes fortegn og avstemmer hovedboken. Ingen separat fradragsmotor,
kvartalsmotor eller hovedbok er opprettet. Se vat-foreign-services.md.

App 0.4.9 bruker native `make_reverse_journal_entry` for kode 87. Faktisk prøve
viste at kjernen kopierer vårt grunnlag uten fortegnsendring, mens appvernet
avviste negativ utgående MVA før registrering. Den ordinære valideringshendelsen
retter bare samsvarende kopiert grunnlag og tillater dokumentert negativ
utgående kode 87. Native beløp, kobling, hovedbok, kansellering, duplikatsperre og
periodelås beholdes. Ingen ny reverseringsmotor eller klasseoverstyring.

App 0.4.10 gjenbruker samme avgiftsradadapter i tilbud, salgsordre og levering.
Faktisk native prøve med delte norske vareavgiftsmaler ga 4 040 i stedet for
3 520 fordi begge avgiftsretninger ble tatt med. Bare utgående native rader ga
riktig beløp gjennom hele kjeden uten ny beregning. Tillegget avgrenser derfor
radkonfigurasjonen og fjerner bare automatisk inngående rader; eksplisitte rader
avvises. Mapping, delmengder, rabatt, kreditnota, betaling og hovedbok er fortsatt
kjernens. Ingen nye felt, mapperklasser eller beregningsmotor. Se vat-sales-chain.md.

App 0.4.11 avgrenser også manuelle 2704/2714-rader til det kvalifiserte NOK-
omfanget. Faktiske native valutabilag viste riktig leverandørgjeld, men feil
avgiftsgrunnlag ved annen avgiftskurs. Fast beløp løste ikke grunnlaget og viste
avrunding i fakturavaluta før NOK. Kjernen har allerede grunnlagsresolvers på
server og i nettleser; disse er identiske med det låste offisielle imaget og
skal undersøkes videre før egen tilpasning. Ingen egen valutakalkulator er lagt
til. Native kreditnotas kurssperre brukes uendret. Se vat-currency.md.

App 0.4.12 bruker de faktisk prøvde native grunnlagskrokene på server og i
nettleser. Gapet er to manglende linjeopplysninger: leveringsdato og MVA-kurs.
To Custom Fields på innkjøpsordre-/fakturalinjer dekker dette. Native Property
Setter gir fem transaksjonsfelt ni desimaler; NOK og dokumenttotal beholder to.
Kjernen beregner satser, avrunding, ordreoverføring, kreditnota, hovedbok og
betalingsvalutadifferanse. Ingen ny avgiftsmotor, journal eller kurskilde.
Se vat-currency.md for faktiske prøver og avgrenset registrert tjenesteflyt.

App 0.4.13 utvider samme metadataretting til native reversering av eksisterende
importbilag på 81/82/83/84. Kjerneprøven viste riktige debet-/kreditbeløp og
kopiert positivt grunnlag. Bare eksakt match mot originalen får snudd grunnlag;
ingen ny import- eller reverseringsfunksjon. Se vat-import.md.

## Kvartalsgrunnlag før registrering

Tax Withholding er faktisk prøvd på tvers av leverandører og etter kreditnota:
den gjelder per part, utløses ved likhet og trekker fra leverandørgjelden.
Den dekker ikke norsk kvartalsplikt. App 0.4.14 bruker derfor native Item Tax
Template og eksisterende beregner på en ulagret kopi til beregnede avgiftsdetaljer,
og native Journal Entry for differansen i skyldig MVA. Ingen ny beregningsmotor,
regnskapsregister, bekreftelsesflate, klasseoverstyring eller kjerneendring.
Kjernens get_doc(for_update=True) laster allerede dokument og barn under lås;
appens egen dupliserte innlasting ble fjernet før levering. Satsens eksisterende
vern etter bokføring beholdes. Se vat-quarterly.md for dokumentert norsk gap.


## MVA: dokumentert innførsel og kjernebasert eksport, 0.4.15

Deklarasjonsdato/-referanse bruker native Journal Entry-felt; kode 85 bruker
faktisk Purchase Receipt med tre metadatafelt og private originalvedlegg.
Varefaktura, toll-/kostnadsfaktura, Landed Cost Voucher, valutabetaling og
MVA-oppgjør bruker standard ERPNext. Ingen importmotor, egen dokumenttype eller
parallell hovedbok. Periode og rapportgrunnlag følger faktisk deklarasjon.
Se [arbeidsflyt, kilder og avgrensninger](vat-import.md).

Eksportprøven gjenbruker eksisterende avgiftsmal og native tilbud, ordre,
levering, EUR-faktura, delkreditnota, betaling/refusjon og engelske PDF-originaler.
Utenlandsk kundeadresse overstyrer ikke valgt innenlandsbehandling. Ingen ny
eksportkode er nødvendig. Tilbakegående tjenestefradrag prøves med native
bilag i registreringsterminen; tidligere faktura omskrives ikke.

Hele MVA-planen er fortsatt åpen for lav sats på utenlandske tjenester,
valutatillegg og resterende verdsettingskombinasjoner. Teknisk kvalifisering
er ikke generell norsk regnskapsaksept eller faktisk portalinnsending.

## 0.4.16: satsvalg og eksisterende tilleggsgrunnlag

Før tilpasning bestod faktisk native 12 % med fradrag og delkreditnota. Påvist
gap var egne hardkodede 25-prosentkontoer/malnavn. Samme konfigurasjon bruker
nå 25/12 og eksisterende kontoer/koder, også med samlet kvartalsgrense.
Valutaadapteren leser kjernens eksisterende per-linje «previous row total» via
standard radhenvisning. Kvartalskopien lar kjernen fordele opprinnelige tillegg
og rabatt; ingen ny fraktfordeler, valutamotor, hovedbok eller arbeidsflate.
Se vat-currency.md og vat-quarterly.md for prøvde beløp og gjenværende grenser.
