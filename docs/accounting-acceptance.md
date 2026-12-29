# Samlet regnskapsprøve og forenkling

## Gap og kjernevalg

Salg, kjøp, kreditnota, betaling, bankavstemming, MVA, SAF-T og ENK-grunnlag har
separate prøver. Det mangler en sammenhengende kontroll der de samme ordinære
bilagene følges helt til rapportene og gjennom eksportert backup/gjenoppretting.
Dette er et testgap, ikke behov for ny regnskapsfunksjon eller kontrollside.

`runtime-accounting-cycle.py` gjenbruker den eksisterende prøven i
`runtime-core-accounting.py`: ERPNext-importør, faktura/retur, Payment Entry,
Bank Transaction, `reconcile_vouchers` og resultatrapport. Den norske appens
MVA-spesifikasjon, SAF-T og ENK-grunnlag leser de samme kildene. Testdata
forblir isolert fra brukerens server og Recommand.

Den aktuelle ikke-registrerte prøven har salg 1 000, salgskreditnota 200,
kjøp 500 inklusive ikke-fradragsført MVA, kjøpskreditnota 125, bankrente 50 og
betalt personlig forskuddsskatt 200. Forventet resultat er 475 og bank 275;
reskontro er oppgjort og bankpostene avstemt. Personlig skatt er egenkapital,
ikke driftskostnad. Rapportene beholder dette skillet og viser ingen
fradragsført eller utgående MVA. Native Period Closing Voucher overfører
årsresultatet 475 til egenkapital, mens årsgrunnlaget fortsatt viser resultatet.
Prøven bruker et separat syntetisk foretak slik at senere språk-/enkeltprøver
ikke endrer de samme bilagene før restore-verifikasjonen.

SAF-T krever komplette native bankgrunndata og kontokoblinger. Prøven velger
uttrykkelig eierkonto 2070 → egenkapital 2050 for dette eksemplet; programmet
gjetter ikke mellom positiv og negativ egenkapital. ENK-rapportens manglende
vurderinger av skatte-/formuesverdier skal fortsatt vurderes før innsending.
En korrekt resultatberegning alene gjør ikke hele skattemeldingen ferdig.

## Språk og dokumentasjon

Gjenbruk den native oversettelseskatalogen og eksisterende nettleserprøver.
Utvid katalogkontrollen til appens senere tilkomne dokumenttyper; bare konkrete
mangler skal gi nye oversettelser. Behold tekniske koder og brukerens navn.
Gjeldende overlevering og EHF-veiledning skal skilles fra historiske
arbeidsnotater, slik at gamle leverandørvalg og ubekreftede statuser ikke
fremstår som dagens oppsett.

## Årsavgrensning

Denne samlede regnskapsprøven gjelder kalenderåret 2026. Den senere
[avgrensede 2027-beregningen](enk-2027.md) har egne prøver; full 2027-postliste
avventes fortsatt. SAF-T har eget skjema-/årsutvalg. En prøvd åpning i et nytt
år alene kvalifiserer ikke det årets skatteberegning eller næringsposter.
Se [ENK-grunnlaget](enk-tax-basis.md) og [SAF-T](saft.md).

Satsgrunnlaget kontrolleres mot Skatteetatens [MVA-satser](https://www.skatteetaten.no/satser/merverdiavgift/)
og [avskrivningssatser](https://www.skatteetaten.no/satser/avskrivningssatser/),
med den årsspesifikke [næringspostlisten](https://github.com/Skatteetaten/skattemeldingen/tree/master/src/resources/kodeliste/2026).
Dette er teknisk kvalifisering, ikke regnskapsmessig godkjenning av brukerens
foretak eller innsending av MVA-melding/skattemelding.

## Gjentakbar kontroll

`tests/runtime-smoke.sh` oppretter scenariet i den vanlige appjobben, eksporterer
backup, gjenoppretter og migrerer med samme driftsrutine, og kjører deretter
prøvens `verify`. Eksakte kilde-/GL-ID-er, faktura-/returreferanser, beløp,
bankkoblinger, MVA-rader og den private SAF-T-filens hash sammenlignes.
Eksisterende prøver for registrert MVA, satser, import/eksport, saldoavskrivninger
og årsgrunnlag beholdes i samme jobb.

Den utvidede språkprøven dekker 181 dokumenttyper og 5 948 felt-, hjelpe- og
valgtekster på den låste kjernen. Nettleserprøvene for norsk navigasjon og
norsk/engelsk PDF kjøres fortsatt i appjobben. Endringen innfører ingen nye
produktfelter, skjemaendringer eller erstatning for eksisterende kjernefunksjon.
