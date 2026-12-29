# Overlevering – gjeldende status

ERPNext er prosjektets grunnlag. Dolibarr Norway er satt på vent.
Utvikling skjer i Codex-arbeidsmappen og GitHub; brukeren kjører oppdateringer
på egen server. Ingen ny installasjon eller flytting av eksisterende data.

## Arbeidsregler

Les [AGENTS.md](../AGENTS.md). ERPNext-kjernen er førstevalget; dokumenter et
faktisk norsk gap før ny kode. Bruk konfigurasjon, ordinære hendelser og den
eksterne appen. Behold standardmodulene og senere uttrykkelige brukervalg.
Bare `staging` og `main`: test, PR fra staging, grønne aktuelle CI-resultater,
sammenslåing og synkronisering uten force-push. Varig brukergodkjenning gjelder
promotering; serveroppdateringer kjøres fortsatt av brukeren.

Bevar data, nummerserier, private originaler, passord og krypteringsnøkkel.
Ingen private selskaps-/serveropplysninger i repoet. Skjemaendringer krever
backup, migrering og restore-prøve. Teknisk kvalifisering og regnskapsmessig
aksept er forskjellige milepæler.

Serveroppdateringer leveres nå som den kjørbare `scripts/update.sh`, etter
brukerens bestilling. Den pakker inn eksisterende Git-/bygg-/oppdateringskommandoer;
ingen ny installasjon, backupmotor eller migreringsmotor. Brukeren har bekreftet
oppdatert 0.4.46. Neste manuelle prøve er [faktura og delkreditnota gjennom
betaling og bankavstemming](test-invoice-bank.md); faktisk gjennomføring av
denne prøven er ennå ikke bekreftet.

## Gjeldende leveranse

- [Dokumenter](sales-documents.md): norsk/engelsk tilbud, faktura og kreditnota,
  native nummerering og private PDF-originaler. Fra 0.4.45 bruker faktura-/kreditnotakladder
  [native sletting](draft-lifecycle.md); bokførte/kansellerte dokumenter og originaler bevares.
  Fra 0.4.46 brukes også native kladdredigering, amendment og administrasjon av
  andre nummerserier; se [gjennomgangen av øvrige sperrer](guard-review.md).
- [Språk](language.md): målrettet bokmålskatalog, native menyer, hjemskjermer,
  venstre applinje og datovelger. Ingen påstand om full oversettelse av alle moduler.
- [Foretak](norwegian-chart.md): norsk kontoplan, standardkontoer og faktisk
  MVA-status. Brukerens foretak er opplyst ikke registrert; senere registrering
  velges med virkningsdato, aldri automatisk fordi registrering er planlagt.
- [MVA](vat-plan.md): native fakturalinjer/fradrag og ordinære bilag som kilder,
  avstemt norsk rapportgrunnlag, oppgjør og dokumentbevaring. Portalinnsending
  utføres av brukeren; direkte innsending er ikke bestilt.
- [SAF-T](saft.md): eksport med årstilpassede lister, kontroll mot hovedbok,
  kilder og inngående/utgående saldo. Ikke en alternativ hovedbok.
- [ENK](enk-tax-basis.md): næringsgrunnlag for 2026 og [avgrenset 2027-beregning](enk-2027.md),
  skattemessige saldi, dokumenterte årsopplysninger og native periodestenging.
  Ingen full personlig skatteberegning eller automatisk innsending. Offisiell
  2027-næringspostliste mangler i kvalifisert kildegrunnlag; rapporten varsler
  dette og bruker ikke 2026-koder som erstatning.
- [EHF](ehf.md): Recommand er valgt transport. Eksisterende EDocument-generator
  og native ERPNext-faktura/nummer brukes. Brukeren har bekreftet faktura og
  kreditnota i playground med ERPNext-PDF vedlagt. Brukeren har også bekreftet
  at mottaket er flyttet til Recommand og fungerer i produksjon. Utgående
  produksjonslevering og faktisk utenlandsk mottakerinnlesing er ikke bekreftet.
  Dette endrer ikke ERPNexts teststatus eller faktisk MVA-registrering.
- [Samlet regnskapsprøve](accounting-acceptance.md): samme native bilag følges
  gjennom bank, MVA, SAF-T og ENK, også etter eksportert gjenoppretting.

## Videre rekkefølge

Bestillingen «punkt 3 og 4 mens vi venter» gjelder den siste sluttkontrollplanen:
samlet regnskapsprøve, deretter språk og forenkling. Den må ikke forveksles med
hovedplanens historiske nummerering nedenfor.

1. Samlet regnskapsprøve og språk-/dokumentgjennomgang inngår nå i CI.
   PR og aktuelle kontroller må være bestått før promotering; se
   [prøvens omfang og begrensning](accounting-acceptance.md).
2. Fullfør 2027-næringspostene når offisiell årsliste er publisert og
   kilde-/felt-/fortegnsprøve og native flyt er kvalifisert.
3. Recommand-produksjonsmottak er bekreftet av brukeren etter overføring fra
   tidligere aksesspunkt. Kvalifiser fortsatt utgående produksjonslevering og
   ordinær håndtering av mottatte dokumenter. Ingen blinde gjentatte sendeforsøk.
4. Faktisk utenlandsk faktura/kreditnota må prøves med registrert mottaker,
   riktig profil og importkontroll før dette loves som ferdig leverandørflyt.
5. Gjennomfør brukerens driftsaksept: gjeldende main, riktig foretak/bank,
   rettigheter, faktisk backup/gjenoppretting og første ordinære bilag.

## Hovedplan: avtalt søndag 18. oktober kl. 18.44

Nummereringen under er den bruker viser til. Bestilling 19. oktober: sluttfør
punkt 5–7, med hele MVA-planen først. Integrasjoner/EHF er punkt 8.
Brukeren videreførte uttrykkelig EHF 28. oktober: SAF-T → ENK/årsavslutning
→ EHF med faktisk levering/kvittering → samlet sluttkontroll. Tidligere annen
nummerering er erstattet her.

1. **Minimal norsk app og trygg oppdatering.** Native nummerserier/filer,
   dokumentbevaring, oppdatering, migrering og gjenoppretting.
2. **Norsk språk og dokumenter.** Norske skjermbegreper og norsk/engelsk
   tilbud, faktura og kreditnota.
3. **Foretaksoppsett.** Norsk kontoplan, standardkontoer, bank, nummerserier
   og ikke-MVA-registrert foretak.
4. **Vanlig regnskapsflyt.** Salg, kjøp, kreditnota, betaling og bankavstemming,
   inkludert aktuelle utenlandstransaksjoner og avgiftsvalg.
5. **MVA.** Hele [MVA-planen](vat-plan.md): registrering, satser, behandlingskoder,
   fradrag/linjevalg, innenlands/utlandsflyt, avstemt portalgrunnlag og oppgjør.
   Direkteinnsending er ikke bestilt.
6. **SAF-T.** Norsk eksport avstemt mot hovedbok, åpning, reskontro og kilder.
   Kvalifiser format, årsversjon og gruppelister. Må være klart før ordinær
   elektronisk bokføring tas i bruk.
7. **ENK og årsavslutning.** Eiertransaksjoner, forskuddsskatt, avskrivninger,
   native periodestenging/låsing og årsspesifikt, sporbart rapportgrunnlag.
   Native Asset alene er ikke norsk skattemessig saldoregel.
8. **Integrasjoner og sluttkontroll.** Valgfri ekstern integrasjon i separat
   prosjekt, EHF med faktisk levering/kvitteringer, deretter samlet aksept.

Bruk kjernen først og test hvert støttet område før neste. Tekniske prøver og
regnskapsmessig aksept skal fortsatt skilles. Faktisk serverkonfigurasjon og
portalhandlinger utføres av brukeren; Codex arbeider i arbeidsmappen og GitHub.

## Historikk og referanser

[Historiske arbeidsnotater](handover-history.md) bevarer tidligere undersøkelser,
delleveranser og testspor. De er ikke dagens restanseliste. Se også
[referanser](../references/README.md) og områdedokumentene over. Private testbevis
ligger i ignorert `local-handover/`; ingen hemmeligheter skal legges i Git.
