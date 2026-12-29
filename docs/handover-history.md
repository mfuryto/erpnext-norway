# Historiske arbeidsnotater – til og med 0.4.43

Dette arkivet beskriver tidligere vurderinger. Gjeldende status står i
[overleveringen](handover.md); eldre leverandørvalg og restanser er ikke gjeldende plan.

# Overgang til ERPNext Norway

Gjeldende ENK-status er samlet i avsnittet **ENK punkt 7: samlet årsgrunnlag,
0.4.37** nederst. Eldre delleveranser nedenfor er historikk. EHF følger etter
det avtalte årsgrunnlaget.

Beslutning 2026-10-18: ERPNext blir prosjektets videre grunnlag. Dolibarr Norway
settes på vent; repo, historikk, installasjonsfiler beholdes. Ingen ny backup av Dolibarr eller tilbakeføringsfunksjon skal lages. Dolibarr er
oppgitt ikke tatt i ordinær bruk, så ingen produksjonshistorikk skal migreres som standard.

## Førende prinsipp

Brukeren har gitt varig godkjenning til promotering: ferdige endringer skal alltid
fra staging til main gjennom PR og beståtte aktuelle CI-kontroller, uten ny
godkjenningsrunde. Synkroniser staging etter sammenslåing uten force-push. Dette
gir ikke servertilgang; brukeren kjører fortsatt serverblokkene selv.

ERPNext-kjernen er primær. Dolibarr Norway, ENK Norge og Peppol-tilleggene brukes
som referanser. Ikke installer dem automatisk, kopier tidligere kontrollag eller
bygg en ny brukerflate rundt hele ERPNext. For hvert område registreres bare:
krav → prøvd kjernefunksjon → faktisk gap → minste tilpasning → regnskapsfasit.
En slik intern arbeidsmatrise er ikke en bestilling av en ny kontrollside.

## Overført kunnskap og bevis

Referansegrunnlaget er Dolibarr Norway 0.86.0 ved commit
`cc5cb151c1bca9eb4c6b84dd69305191e2e3ef29`.
Se særlig docs/purchase-vat.md, docs/vat-period-close.md, docs/tax-accounts.md,
docs/saft-export.md, docs/year-end.md, docs/enk-tax-return.md, docs/deductions.md,
docs/paperless-accounting.md, docs/balance-overview.md og de faktiske
testene purchase-deduction.php, year-end-cycle.php og balance-overview.php.
Historiske planer er ikke fasit for nåværende dekningsgrad.

Full evaluering med PDF, testresultater og kildehenvisninger ligger lokalt i den
ignorerte mappen `local-handover/evaluation/`. Bevisarkivet inneholder ikke API-nøkler,
passord eller site-konfigurasjon. Det er testbevis, ikke et produksjonsoppsett.
Eksterne kilde- og datasetters lisens/proveniens må følge eventuell senere gjenbruk.

Utprøvd ERPNext 16.51.1/Frappe 16.52.0:

- 20 regnskapstilfeller besto samlet; ytterligere to prøver besto for blandet
  fradragsrett per linje og leverandørbetaling/avstemming etter årsskiftet.
- Fem HTTP-prøver besto: egendefinert felt gjennom standard REST, lesing,
  foretaksfiltrering, skriveavvisning og privat fil som ikke kan leses av gjest.
- Alle 745 kontonumre kunne importeres. Direkte kopiering av kildens payable-type
  ga feil standard leverandørkonto (2740); sett 2400 og øvrige defaults uttrykkelig.
- Fullt/delvis/intet MVA-fradrag og reverse charge kan føres med native avgiftsrader.
  Det tekniske maloppsettet er ikke ferdig norsk linjevalg eller norsk MVA-rapport.
- F######, K###### og T###### virket, men nummer tildeles ved lagring av kladd.
  Tidligere kladd kunne slettes mens senere nummer ble stående. Utstedelsesnummer,
  samtidighet og revisjonsspor må løses; masken alene lukker ikke gapet.
- Private filer er tilgangsstyrt, men administrator kunne slette et vedlegg fra
  en bokført kjøpsfaktura gjennom File-API. Norsk dokumentbevaring trenger vern.
- Bokmål er ufullstendig i faktiske skjermbilder. Lokaliser regnskapsflyten og malene
  målrettet; ikke anta at språkvalget gjør alt norsk.
- Period Closing Voucher og Accounting Period er native. I denne versjonen
  sperret også ferdig Period Closing Voucher postering/kansellering i perioden.
- Standardinnstillingen Enable Immutable Ledger var 0. Originaler og motrader
  ble beholdt i begge prøvde moduser, men reverseringsdato/rapportutvalg er forskjellig.
- Core-prøvene brukte administrator for bokføring. Vanlig eierbruker må kvalifiseres
  i den norske produktflyten, med rettigheter og negative prøver.

ENK Norge ved `94406e542ed991a8de237b9de44b8d1dd576b566` ble også undersøkt.
28 databasefrie prøver besto. På den nyere kjernen besto 186 av 187 integrasjonsprøver;
én timeseddeltest traff overlappende timer før den forventede satskontrollen.
Dette er et testavvik, ikke bevis på at vanlig timefakturering er feil. Appen er
referanse, ikke valgt produktavhengighet. Den bygger mye egen flate og har avgrenset
2026-omfang. EHF, flere bransjer og flere driftsmiddelsalg er ikke ferdig dekket.

## Produktomfang som videreføres

- Generisk norsk modul for varer og tjenester, ikke en programvarebransjemodul.
- Første konkrete regnskapsaksept: ett norsk ENK uten ansatte, NOK, kalenderår,
  norske bedrifts-/offentlige kunder og uttrykkelig kvalifiserte utenlandsforhold.
- Norsk/engelsk tilbud, faktura og kreditnota. Faktura/credit F/K med seks løpesifre,
  tilbud T med seks, kunde/leverandør med fem sifre og valgfritt skille/prefiks.
  Uavhengige stigende serier og brukerens startnummer må ivaretas med kjernen først.
- NOK er første støtteomfang. Omtrentlig EUR-pris er valgfritt, ikke ny valutamotor.
- Ingen sjekkbetalinger i norsk bruk. Ikke omdøp bank til balanse; bruk native balanse.
- MVA-melding leveres i Skatteetatens portal først. Direkteinnsending er ikke bestilt.
- ENK forskuddsskatt er personlig skatt; betalingen er en eiertransaksjon i foretaket
  når den faktisk går fra foretakets bank, ikke en driftskostnad.
- Årsgrunnlag skal hjelpe utfylling av næringsspesifikasjonen og vise sporbarhet,
  men ikke utgi seg for å være en full personlig skatteberegning eller innsending.
- Oppstartsveileder: enkel status, forklaring og lenker. Vanlige oppgaver på naturlig sted.
- Uttrykkelig språkkrav: oversett engelske elementer og rett feil norske fagbegreper
  i støttet arbeidsflyt og dokumenter. Følg [språkkrav og arbeidsordliste](language.md).
  Norsk språkvalg alene lukker ikke dette gapet; rettelser leveres i ekstern app.
- Oppdatert modulvalg: Behold ERPNext sitt standardoppsett for alle moduler.
  Tidligere skjuling av Lager, Produksjon, Prosjekter og Kvalitet tilbakeføres.
  Bevar senere brukervalg. Se [moduloppsett og aksept](module-defaults.md).

Bruk faktisk registreringsstatus, virkningsdato og gjeldende regelverk. Ikke anta
MVA-registrering bare fordi det skal faktureres. Foretaksform og kontoer er konfigurasjon.
Ikke utvid automatisk til AS-årsregnskap, lønn, utenlandske forbrukerregler eller særnæringer.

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

## Videreføring av driftsprøver

Oppfølgingsarbeidet utvider den syntetiske Compose-testen med faktisk WebSocket
Upgrade, native PDF-rendering og backup/gjenoppretting av et innsendt syntetisk
bilag, hovedbok, offentlige/private vedlegg og en kryptert verdi. Etter gjenoppretting
kjøres migrering, HTTP og avvisning av gjest på privat vedlegg. Se
[driftsaksept](acceptance-runtime.md) for avgrensningene og
[kjerneoppsett og gap](core-minimum.md) for neste arbeidspakke.
Dette endrer ikke en kjørende server og kvalifiserer ikke den fremtidige norske appen.

## EHF som må videreføres

SendRegning er valgt leverandør etter brukerens korrigering 30. oktober.
Se [EHF-planen](ehf.md) for undersøkte standardtillegg og skillet mellom å utstede
en faktura og å transportere ferdig EHF. ERPNext beholder nummerering, beløp og
regnskapsføring. Faktisk levering av faktura/kreditnota, status, feil og kvitteringer
gjenstår. Tidligere Peppyrus-prøver er ikke grunnlag for videre leverandørvalg.
Hemmeligheter skal aldri legges i chat eller Git.

## Første beskjed i den nye samtalen

Les AGENTS.md og denne filen. Kontroller staging/main, lokale endringer og tidligere
aksept før arbeid. Fullfør først driftsgrunnlaget og trygg portovergang. Deretter
prøv ERPNext-kjernen områdevis og implementer bare de dokumenterte norske gapene.
Ikke gjenoppta utvikling i Dolibarr Norway uten ny uttrykkelig instruks.

## Videreføring: norsk kontoplan og vanlig eier

Den lisensierte kilden, konverteringen og native import er nå versjonert i
`resources/norway-chart/`. [Kontoplanoppsettet](norwegian-chart.md) beskriver
standardkontoer og at norsk kjerneoppsett setter en MVA-mal som standard uten
registreringsstatus. Det valget må fjernes for et ikke-registrert foretak.

En vanlig eierbruker uten System Manager har bestått syntetisk salg, kjøp,
kreditnotaer, betalinger og bankavstemming med den importerte norske planen.
Native resultat er 475, bank 275 etter separat eiertransaksjon. Alle 745 koder/navn,
reskontro og avgiftsstandarder kontrolleres etter eksportert backup/restore og
migrering. Dette er ikke utført på brukerens server. Nummerering, dokumentvern,
språk, norsk avgiftsvalg og rapportering gjenstår som beskrevet i planen.

## Videreføring: minimal ekstern app

`apps/erpnext_norway/` inneholder minste tillegg for de påviste hullene i
[native kontroller](native-controls.md). [Appbeskrivelsen](norwegian-app.md)
angir oppsett, avgrensninger, bygging og native oppdatering. Ingen kjernefiler,
nummermotor eller filoppbevaring erstattes. Native egenskap protect_attached_files,
Document Naming Rule og standard kansellering/kreditnota brukes.

Appen bevarer nummererte fakturakladder og bokførte/kansellerte regnskapsbilag,
beskytter vedlegg mot de prøvde endringene og lar ny dokumentasjon legges til.
Nye native regler seedes bare på tomme registre uten eksisterende regler.
Brukte tellere og eksisterende valgmuligheter tilbakestilles ikke av migrering.
Ved native samtidighetskonflikt rulles transaksjonen tilbake; et nytt lagringsforsøk
må bevare sekvensen. Det tilføyes ingen egen produkt-retry eller utstedelsesteller.

Oppdateringen tar full backup før imagevalget endres og bruker install-app/migrate.
Feil etter migreringsstart åpner ikke gammel kode mot muligens endret database.
Appen og bevaringsvern inngår i separat Compose-prøve og eksportert restore.
Faktisk oppdatering av brukerens server er fortsatt ikke verifisert her.
Språk- og dokumentpunktet videreføres i app 0.2.0, se nedenfor. Neste produktpunkt
er korrekt foretaks-/MVA-oppsett og normal avgiftsflyt.

## Presisering: norsk mal ved selskapsoppretting

Brukeren har ingen data i selskapet og vil opprette det på nytt. Norsk kontoplan
skal være en ordinær standardmal, ikke en etterfølgende manuell slette-/importoppgave.
Appen leverer nå Norsk kontoplan via native malvalg/trevisning og create_charts,
med standardvalg for nye Norway/NOK-selskaper. Eksisterende selskaper, eksplisitte
malvalg og kopiering fra selskap overtas ikke automatisk. Se norwegian-chart.md.
Endringen prøves med ekte Company-oppretting, alle 745 navn/koder, standardkontoer,
native forhåndsvisning og uendrede eksplisitte valg før push/PR.

## Videreføring: bokmål og salgsdokumenter

App 0.2.0 leverer målrettede native CSV-rettelser og Jinja Print Formats for tilbud,
faktura og kreditnota på bokmål/engelsk. Den bruker eksisterende beregning,
formatteringsfunksjoner, avgiftsmaler, språkvalg og File. Vanlig on_submit lagrer en
privat PDF ved innsending/bokføring; det er ikke en utsendelseskvittering. PDF-feil
stopper innsending. Ingen etterlagring av historiske originaler ved migrering.
Innsendte/kansellerte tilbud og vedlegg får samme bevaringsprinsipp som bilag.
Egne maler og senere standardvalg bevares. Se [salgsdokumenter](sales-documents.md)
og [språkaksept](language.md) for faktisk omfang og avgrensninger.

Oppdateringsblokker skal heretter hente gjeldende origin/main med fetch, switch og
fast-forward, uten target/revisjonslås. Bygg deretter appimage og bruk den eksisterende
backup-/migreringsoppdateringen. Brukeren kjører blokken; ingen servertilgang er gitt.
Neste arbeidspakke er korrekt registreringsstatus/defaults og native MVA-behandling
ved vanlig registrering. Brukerens foretak er ikke MVA-registrert. SAF-T og øvrige
planpunkter gjenstår før samlet regnskapsmessig produksjonsaksept.


## Korrigert bestilling: bredt skjermspråk og native modulvisning

App 0.2.1 utvider norsk skjermspråk utenfor dokumentene til grunndata, innstillinger,
felt/valg/hjelpetekster i 173 dokumenttyper, felles Desk og regnskapsrapportfiltre.
VAT = MVA. Se language.md og runtime-ui-language.py; ikke påstå at hele ERPNext er
manuelt språkgodkjent basert på katalogtelling.

Brukeren vil nå beholde ALT standard moduloppsett. Tidligere instruks om å skjule
Produksjon/Prosjekter/Kvalitet er trukket tilbake. module-visibility.py tilbakefører
vår tidligere profil én gang, inkludert Lager, og oppdateringen kjører dette etter
migrering. Ingen ny profil tildeles. Senere egne valg og andre profiler beholdes.
Se module-defaults.md. Serveren oppdateres fortsatt bare av brukerens kommandoblokk.


## MVA-del 1: registrering nå og senere overgang

Brukeren er ikke registrert nå, men planlegger senere registrering. Ikke bygg et
oppsett som permanent fjerner MVA eller aktiverer den på grunn av planen alene.
App 0.3.0 legger registreringsstatus og bekreftet virkningsdato i native Company.
Eksisterende status gjettes ikke. Native Tax Rule fra-dato, avgiftsmaler og kategori
brukes til ordinær innenlandsk 25 %-behandling med 2700/2710 i norsk kontoplan.
Ingen egen avgiftsberegning, hovedbok eller historikktabell. Company har allerede
native Version-sporing. Sales Invoice sitt company_tax_id lagrer riktig MVA-merke.
Bokførte dokumenter etterbehandles ikke når foretaksinnstillingen endres.

Se vat-registration.md og runtime-vat.py/browserprøven for før-/etterdato,
framtidig godkjent dato, sperret tidlig fradrag, originaltro kreditnota og bevarte
PDF-er. MVA er ikke samlet ferdig med dette: linjefordelt fradrag, reduserte satser,
fritak/unntak, utland, portalgrunnlag, oppgjør/avstemming og kvittering gjenstår.
Tilbakegående avgiftsoppgjør vurderes særskilt; ikke endre gamle kjøp automatisk.

MVA-navngiving: native norske standardmaler navngis med Utgående/Inngående MVA
og ERPNext-standard. Vareavgiftsmaler/kategori er nøytrale. Appmalene heter
Utgående MVA 25 % og Inngående MVA 25 % – fullt fradrag. Migrering bruker native
rename_doc for lenker, uten sammenslåing av kollisjoner eller endring av bilagsbeløp.


## Videreføring: native MVA-linjer, rapport og oppgjør

App 0.4.0 utvider de dokumenterte innenlandsprøvene med 25/15/12 %, separate
null-/unntaksvalg, fullt/delvis/intet kostnadsfradrag og native kreditnota/rabatt.
Norsk MVA-spesifikasjon leser native avgiftsdetaljer og avstemmer mot hovedbok.
Leverandørens fakturadato styrer MVA-perioden; bokføringsdato endres ikke.
Native Journal Entry brukes til oppgjør, differanse ved rettelser og bankføring
av betaling/refusjon. Privat File bevarer grunnlag, innlevert melding og kvittering,
inkludert nullgrunnlag uten et fiktivt nullbilag. Ingen direkteinnsending.

Prøvd med vanlig eier: blandet salg gir 520 MVA, kjøp med 60/0 % gir 150 fradrag
og 2350 kostnad; oppgjør 270 og refusjon 100 følger native betaling/bankavstemming.
En sen kjøpsfaktura gir bare 100 i differanseoppgjør for sin dokumentperiode.
Samtidig bokføring av to foreldede oppgjørskladder gir ett oppgjør; kjernens
transaksjonelle tilbakerulling beholdes uten egen retry-motor.

Hele punkt 5 er fortsatt åpent. Se vat-plan.md for gjenstående utland/import,
ikke-registrert kvartalsterskel, ordre-/mottakskjede og øvrige kombinasjoner.
Native Valuation and Total er prøvd for 1100 lager-/driftsmiddelkost ved 60 %
fradrag, men er ennå ikke koblet til appens fradragsvalg. Fullfør disse gapene
før punkt 6 SAF-T og punkt 7 ENK/årsavslutning. Integrasjoner/EHF er punkt 8.

## Videreføring: kreditnota etter endring av avgiftsmal

App 0.4.1 bruker de opprinnelige ratene som allerede er lagret på fakturaen
når dagens vareavgiftsmal avviker. Native kreditnotaberegning og hovedbok
beholdes. To delkreditnotaer etter 25→12 %-malendring og kjøpskreditnota
etter endret fradragsfordeling inngår i appprøven. Originale PDF-er og
brukerens senere malvalg beholdes; uendrede satser gir ingen ekstra mal.
Dette lukker bare dette kreditnotagapet. Resten av MVA-planen gjenstår.

## Videreføring: MVA ved lager-/driftsmiddelkjøp

App 0.4.2 fører fradragsvalget gjennom native innkjøpsordre, varemottak og faktura.
Valuation and Total brukes til kapitalisering. Ved endret fradrag på faktura
brukes kjernens avgiftsdetaljer og native Landed Cost Voucher; ingen egen
avgiftsberegning eller hovedbok. Native driftsmiddel- og lagermotkontoer er ulike
og håndteres etter de faktiske posteringene. Kumulativ fordeling av mottakets
beløp bevarer siste øre ved delfakturering. Native kansellering tilbakefører
justeringen, mens mottak, justeringsbilag og vedlegg beholdes.

Retur bruker opprinnelig fakturas behandling og eksisterende native faktura-/
mottakslenker. Ved flere alternativer velges kilden i de eksisterende linjefeltene.
Senere malendring påvirker ikke opprinnelige satser. Manuelt valg av Asset-
oppretting beholdes. Kontoer opprettes ikke automatisk for lageroppsettet.
Se vat-valuation.md og native lager-/driftsmiddelprøvene, nettleserprøven og
samtidighetsprøven. Backup/restore kontrollerer bilagslenker, verdier og PDF-bytes.

Hele MVA-planen er fortsatt åpen. Flere linjer med MVA-verdsetting på frakt via
On Previous Row er et dokumentert, fortsatt sperret kjerneavvik. Utland/import,
resterende ordrekjeder og øvrige kombinasjoner gjenstår før SAF-T og ENK/årsgrunnlag.


## Videreføring: velg eksisterende returmottakslinje

App 0.4.3 viser native pr_detail som standard Autocomplete på kjøpskreditnota.
Flere returlinjer på samme returmottak kan dermed skilles uten nye felt eller
arbeidsflater. Originale dokumenter leses med vanlig dokumenttilgang, og en
uttrykkelig ugyldig kildelinje avvises fremfor automatisk omvalg. Native antall,
duplikatvern og postering beholdes. Kjerneprøven avklarte dessuten at flere
fakturalinjer mot samme mottakslinje allerede avvises; denne regelen omgås ikke.
Se vat-valuation.md og runtime-vat-return-sources-prøvene. Øvrig MVA-plan er åpen.


## Videreføring: frakt med lager-/tjenestelinjer

App 0.4.4 bruker native Total + Landed Cost Voucher når flere linjer og MVA på
frakt ikke kan bruke Valuation and Total korrekt. Beløp kommer fra native Item
Wise Tax Detail, og kjernen fører verdi, hovedbok, retur og kansellering. En
readonly Check på native LCV skiller appopprettet mottaksfordeling fra manuelle
bilag; ingen ny tabell eller arbeidsflate. Eksisterende fakturalenke beholdes.
Mottaksbaserte fakturaer bruker differansen og kumulativ fordeling av siste øre.

Fraktredigering i standardskjermen oppdaterer den ordinære forhåndsberegningen.
Inkludert MVA følger hvert native grunnlag. Ordinære nettoflyter og manuell
Asset-oppretting beholdes. Driftsmidler i den nye fraktkombinasjonen er fortsatt
sperret: native negativ LCV på retur krever Asset knyttet til returdokumentet,
uten at kjernen oppretter dette. Ikke omgå denne regelen eller åpne kombinasjonen
basert bare på grønt lagerkjøp. Utland/import, SAF-T og ENK følger etter MVA.
Se vat-valuation.md og runtime-vat-freight-prøvene for faktisk kvalifisert omfang.

## Gjenbrukskontroll av hele den leverte løsningen

Etter brukerens presisering er appen til og med 0.4.4 og tilhørende data-/driftskode
kontrollert mot den låste kjernen. [Gjennomgangen](core-reuse-audit.md) kartlegger
hver funksjonsgruppe, eksisterende kjernefunksjon og begrunnelsen for tillegg.
Konkret overlapp er korrigert i 0.4.5: ordinær avgiftsradoppretting bruker nå
native add_taxes_from_tax_template, og brukerens native valg om å slå av denne
automatikken respekteres. Eksplisitte avgiftsrader virker fortsatt. Adapteren
beholder bare nødvendig norsk grunnlag-/fradragsmetadata og ekstra grunnlag på
samme konto. Ingen ny funksjon i MVA-planen leveres gjennom denne oppryddingen.

## Hjemskjermer og alle apper på bokmål

Brukeren meldte fortsatt mye engelsk, særlig knappene under Alle apper,
hjemskjermer og oversikter, og ba også om selvstendig gjennomgang av øvrige hull.
App 0.4.6 utvider native nb.csv for standardmodulenes oppstartsveiledninger,
rapporter/grupper, diagramforklaringer, nøkkeltall, app-/navigasjonsvalg og bank-
og betalingsavstemming. Ingen menyer, veiledninger eller rapportdata erstattes.
Kildedefinisjonene og native onboarding-API inngår nå i kontrollen, i tillegg til
skjemafeltene. Ny nettleserprøve dekker All apps-ikonvisningen og ni hjemskjermer.

Native datovelger mangler nb-lokalisering i det låste imaget. Appen registrerer
språkdata fra nettleserens Intl/CLDR i den eksisterende kontrollen. En uoversatt
lenkeparameter i bankverktøyets intro settes med native form-hook/set_intro.
Engelsk økt og norsk/engelsk PDF beholdes. Se language.md for gap og avgrensning.
Ingen serveroppdatering utføres av Codex; bruker kjører gjeldende main-blokk.

## Kjerneoppdatering før videre MVA

Brukeren varslet ERPNext 16.52.1 / Frappe 16.53.0 og godkjente videreføring av
planen med kontrollert kjerneoppdatering først. App 0.4.7 låser det offisielle
imaget og oppdateringsverktøyets versjonskontroll. Native vern mot sletting av
kansellerte bilag med Immutable Ledger brukes der det nå dekker kravet;
reservevernet beholdes for dokumenterte gjenværende tilfeller. Se
[versjonsoppdateringen](core-update.md) for kildehenvisninger og kvalifisering.
MVA-utland/import, SAF-T og ENK gjenstår i samme rekkefølge. Serveren oppdateres
fortsatt bare av brukeren med gjeldende main og vanlig backup-/migreringsblokk.

## MVA: registrert tjenestekjøp fra utlandet i NOK

App 0.4.8 konfigurerer 25 % omvendt avgiftsplikt i eksisterende vareavgiftsmaler
og gjenbruker fradragsadapteren. Native Add/Deduct, ordre/faktura/kreditnota,
betaling, hovedbok og oppgjør beholdes. Rapporten leser signed kjøpsdetaljer
korrekt og teller omvendt grunnlag én gang. Ingen egen avgiftsmotor, ny tabell
eller ny arbeidsflate. Se vat-foreign-services.md for prøver og avgrensning.
Hele MVA-planen er ikke ferdig: ikke-registrert kvartalsterskel/særskilt melding
og valuta er neste deler før import, resterende MVA-flyt, SAF-T og ENK.

Ikke-registrert kvartalsbehandling er undersøkt videre mot native withholding.
En transaksjonell prøve med ordinære bokførte fakturaer viser at to leverandører
ikke summeres sammen, nøyaktig terskelbeløp utløser trekk, og trekket reduserer
leverandørgjelden. Funksjonen kan derfor ikke tas i bruk uendret som norsk
omvendt MVA. Prøven er med i app-CI, ruller tilbake egne data og oppretter ingen
driftskonfigurasjon. Se vat-foreign-services.md for kilder, faktisk prøve og
åpen akseptmatrise. Ingen ny kvartalsautomatikk eller appversjon er levert her.

## Native reversering av dokumentert kode 87-bilag

App 0.4.9 retter to konkrete gap ved ERPNexts eksisterende «Reverser bilag»:
kopiert positivt MVA-grunnlag får motsatt fortegn ved samsvar med originalens
native MVA-linje, og negativ utgående kode 87 på 2704 tillates før registrering
uten å åpne inngående fradrag. Kjernen lager og fører fortsatt reverseringen.
Ingen nye felt, tabeller, bilagstyper eller arbeidsflater. Prøven dekker vanlig
eier, gjentatt lagring, kansellering, duplikatsperre, registreringsovergang,
native periodelås og eksportert restore. Se vat-foreign-services.md.
Dette fullfører ikke ikke-registrert kvartalsflyt eller MVA-planens punkt 8.


## MVA: blandet sats gjennom den native salgskjeden

App 0.4.10 gjenbruker eksisterende avgiftsradadapter i tilbud/salgsordre/levering.
Kjerneprøven viste at delte vareavgiftsmaler automatisk la inn både inngående og
utgående rader: 4 040 i stedet for 3 520. Native utgående rader alene beregner
riktig; bare konfigurasjonsgapet er rettet. Ingen ny mapping eller avgiftsmotor.
Vanlig eier prøver tilbud → ordre → to delleveringer/delfakturaer med blandede
25/15/12/nullsatser og rabatt, delkreditnota neste periode og kundebetaling.
Samlet utgående 468 minus kreditert 117 gir 351. Nettleser og eksportert restore
inngår i appprøven; se vat-sales-chain.md for avgrensninger. Ingen servertilgang.
Ikke-registrert kvartalsbehandling, valuta og import er fortsatt åpne før SAF-T/ENK.

## MVA: manuelle valutabilag må følge samme avgrensning

App 0.4.11 retter et konkret hull: de eksisterende vareavgiftsmalene avviste
valuta, men manuelle 2704/2714-rader kunne bokføres med grunnlag etter vanlig
bokføringskurs. Native prøve: 100 EUR, bokføringskurs 10, fast MVA 27,50 EUR ga
275 NOK MVA, men rapportgrunnlag 1 000 i stedet for 1 100 ved avgiftskurs 11.
Samme avgrensning gjelder nå faktura, kreditnota, innkjøpsordre og rapport.
Historiske beløp endres ikke. Vanlige valutabilag og NOK-flyten beholdes.
Kjernen har allerede server-/nettleserresolvers for grunnlag; ingen ny adapter
eller valutamotor er levert før presisjon og resten av flyten er kvalifisert.
Se vat-currency.md. Kvartalsbehandling, valuta og import er fortsatt åpne før
SAF-T og ENK. Serveroppdatering utføres fortsatt bare av brukeren.

## MVA: registrerte utenlandske tjenester i valuta

App 0.4.12 bruker kjernens eksisterende grunnlagsresolvers på server og i
nettleser. To ordinære linjefelt dekker dokumentert leveringsdato og MVA-kurs;
kjernen beholder beregning, ordreoverføring, kreditnota, hovedbok og betaling.
Native Property Setters retter mellomregningspresisjon uten å endre NOK- eller
dokumentavrunding. Prøvene dekker 100/60/0 og 33,33 % fradrag, to leveringskurser,
rabatt, delkreditnota, endret registreringsdato, native valutabilag, periodelås,
norsk nettleser og eksportert restore med private PDF-originaler.
Se vat-currency.md. Ikke-registrert kvartal, registreringsovergang og import er
fortsatt åpne før SAF-T og ENK. Serveren oppdateres fortsatt bare av brukeren.

## Kvartalsavklaring etter valutaflyten

Videre kjerneprøve viser faktisk full kreditnota etter terskelpassering:
Tax Withholding beholder settled historikk og trekker 25 fra neste 100 selv
om samlede netto kjøp bare er 1 200. Den kan ikke brukes uendret som norsk
kvartalsbehandling. Prøven ruller tilbake alt og konfigurerer ikke drift.
Sommerfrist for særskilt melding er korrigert til 31. august etter gjeldende
§ 8-3-10. Se vat-foreign-services.md for kilde og konkrete avklaringsspørsmål
om kreditnota over kvartal og registreringsovergang. Brukeren har ikke slik avklaring;
videre kildeavklaring ligger hos prosjektet. Ingen antatt regel eller ny
kvartalsautomatikk er levert. Øvrig MVA-arbeid fortsetter mens dette er åpent.

## Dokumenterte importbilag: native reversering

App 0.4.13 retter bare kopiert MVA-grunnlag ved ERPNexts ordinære reversering
av importkodene 81/82/83/84. Faktisk kjerneprøve viste riktige negative MVA-beløp,
men positivt kopiert grunnlag. Eksisterende fortegnsretting for kode 87 utvides
med eksakt samsvar mot originalens konto, sats, valuta og motsatte beløp.
Ingen nye felt, importmotor eller endring av kjernen. Se vat-import.md.
Dette kvalifiserer dokumenterte hovedboksbilag, ikke full vareimportflyt.

## MVA: kvartalsgrunnlag før registrering

App 0.4.14 lukker det dokumenterte norske terskelgapet med ordinær vareavgiftsmal,
kjernens beregning på en ulagret kopi og native Journal Entry-differanser.
Kjøpsfaktura, leverandørgjeld, kreditnota, betaling og private vedlegg beholdes.
Skatteetatens detaljerte meldingsregler avklarer negativt kvartal og skiller
hel/delvis ordinær registrering; ingen videre regnskapsavklaring kreves fra brukeren.
Se [kilder, arbeidsflyt og avgrensning](vat-quarterly.md). Hele MVA-planen er
fortsatt åpen; lav sats, øvrige valutatillegg, vareimport/eksport og resterende
registrerings-/verdsettingskombinasjoner skal sluttføres før SAF-T/ENK.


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

## MVA: lav sats og ordinære valutatillegg, 0.4.16

Native 12-prosentberegning virket; egne 25-prosentbegrensninger i mal-/kontovalg
var det dokumenterte gapet. Konfigurasjonen utvides til 12 % og kode 88/89,
med samme fradragsfelt, kreditnota, hovedbok og oppgjør. Kvartal før registrering
bruker felles terskel over begge satser. Native tidligere radgrunnlag dekker
valutatillegg; kvartalskopien beholder native tillegg/rabatt og leverandørbeløp.

Lokale native kjeder og norsk nettleser er prøvd. Fresh migrering, alle øvrige
regresjoner og eksportert restore kreves fortsatt i CI før main-promotering.
Se vat-currency.md/vat-quarterly.md. Resten av MVA-planen, herunder tidligere
beskrevne driftsmiddel-/verdsettingskombinasjoner, er fortsatt åpen; ingen
regnskapsavklaring skal etterspørres fra brukeren. Primærkilder undersøkes videre.

## MVA: driftsmidler og native kostnadsfordeling, 0.4.17

Samme native Landed Cost Voucher brukes nå på anleggsmiddel-/tjenestefrakt,
retur og endret fradrag. Konkrete kjernebegrensninger er prøvd før en smal
kooperativ valideringsutvidelse; beløp, hovedbok og Asset-livssyklus er kjernens.
Manuelt opprettingsvalg og vern for innsendte Asset beholdes. Eksisterende
fakturalinjefelt gir norsk returvalg uten å endre mottakets finansielle referanse.
Registrert kapitalisert tjenestekjøp i NOK bruker også eksisterende Add/Deduct.
Se vat-valuation.md for gap, prøver og avgrensninger. Valuta-/kvartalskombinasjoner
for kapitaliserte tjenester er fortsatt åpne. Ingen faktisk serveroppdatering.

## MVA: kapitaliserte tjenester og samlet kvalifisering, 0.4.18

PR #31 er overført til main etter seks grønne kontroller, inkludert native
oppdatering og eksportert restore. App 0.4.18 gjenbruker den prøvde verdsettingen
på registrerte valutakjøp og kvartalsgrunnlag før registrering. Kjerneprøvene
avklarte at egne omfangssperrer, manglende kvartalsmarkering gjennom mottak og
originalantall i native Asset-kontroll var de konkrete gapene. Beløp, hovedbok,
Asset og betaling forblir i kjernen. Ingen nye skjema-/historikkregistre.

Norske skjermbilder, direkte kjøp, mottak, kreditering, endret kvartal/registrering,
25/12 % NOK/EUR og manuell oppretting er prøvd lokalt. Ordinære Journal Entry og
Payment Entry er også prøvd som samlet primærregistrering for dokumenterte
særtilfeller; det bygges ingen ny datoveiviser eller bilagsmotor. Se vat-plan.md,
vat-currency.md, vat-quarterly.md og vat-valuation.md. Fresh CI og eksportert
restore kreves før promotering av denne revisjonen. Ingen serveroppdatering.

## Videreføring 28. oktober: SAF-T-kilder og EHF

MVA-normalflyten i app 0.4.18 er overført via PR #32. Neste arbeid er punkt 6,
med [prøvde native SAF-T-datakilder og konkret eksportgap](saft.md). Native
Data Export og hovedbok er faktisk prøvd med vanlig eier; en eksisterende norsk
1.40-XML-bygger har bestått sine fem byggetester mot gjeldende offisiell XSD.
Dette er grunnlag for gjenbruk, ikke ferdig SAF-T-nedlasting. Prøven for native
eksport/radutvalg inngår både før og etter backup/restore i Compose-testene.

[EHF-videreføringen](ehf.md) samler oppdatert format, undersøkte tillegg,
leverandørgrensesnitt og krav til faktisk levering, status, feil og kvitteringer.
Leverandørvalget er senere endret til SendRegning; se gjeldende EHF-plan.
EHF er uttrykkelig med videre. Ingen ny EHF-/SAF-T-motor eller ekstra app er
innført i denne arbeidspakken. Serveren er ikke kontaktet eller endret.

## Videreføring: første SAF-T-nedlasting i app 0.4.19

[SAF-T-beskrivelsen](saft.md) angir første kvalifiserte nedlasting fra Foretak,
med native GL-/part-/bilagskilder, årskoblinger på Konto, offisiell XSD 1.40
og selektiv MIT-gjenbruk av den prøvde byggeren. Ordinære innenlandske satser,
fullt/delvis/intet fradrag, kreditnota/kansellering, åpning, kostnadssted og
valutabeløp uten MVA inngår i prøvene. Ingen kjernefiler eller bokføring endres.

Hovedplanens punkt 6 er fortsatt åpent: spesialbehandling, avgiftsført valuta,
lager/driftsmiddel/frakt, øvrige dimensjoner/bøker, periodestenging og full
regnskapsaksept skal kvalifiseres. Ukvalifiserte periodetransaksjoner avvises
med referanse, ikke utelates fra filen. EHF er fortsatt uttrykkelig videreført
etter SAF-T og ENK/årsavslutning, inklusive faktisk levering/kvittering.

## Videreføring: SAF-T for omvendt avgiftsplikt i NOK, 0.4.20

Eksisterende eksportadapter utvides til tjenestekjøp med kode 86/87/88/89,
25/12 prosent og fullt/delvis/intet fradrag. Native avgiftsdetaljer og hovedbok
beholdes; netto avgiftsbeløp på kostnadsgrunnlaget følger Skatteetatens eksempel.
Begge MVA-kontoer avstemmes separat. Den gjenbrukte byggeren trenger bare et
valgfritt retningsfelt for avgiftsbeløpet. Ingen ny avgiftsmotor eller postering.

Native faktura, delkreditnota, kansellering og eksportert restore inngår i
prøvene før promotering. Se saft.md for dokumentert gap og avgrensning.
Avgiftsført valuta, kvartalsbilag, import og kapitalisering er fortsatt åpne
i SAF-T; eksisterende MVA-bokføring endres ikke. ENK/årsavslutning og EHF med
faktisk levering, status, feil og kvitteringer følger fortsatt videre.

## Venstre applinje på bokmål, 0.4.21

Brukeren fant Setup/Accounts/Selling/Buying under ikonene helt til venstre.
Den låste kjernen oversetter ikke etiketten som returneres fra dock_entry,
selv om katalogen allerede har Regnskap/Salg/Kjøp. Appen bruker ordinært extend_bootinfo
og native oversettelse på kopier av øktens dock-titler i bokmålsøkter; Setup
får Oppsett i nb.csv. Ingen lagrede moduler, ruter, ikoner eller brukeroppsett
endres. Se language.md. Faktisk venstre applinje, navigasjon, egen etikett
og engelsk økt inngår i nettleserprøven før promotering.

## SAF-T: registrerte tjenestekjøp i valuta, 0.4.22

Kjerneprøven viser at Item Wise Tax Detail allerede lagrer NOK-beløp og
NOK-grunnlag med native kumulativ avrunding. Adapteren bruker disse verdiene
for utenlandske tjenester med kode 86/87/88/89, inklusive delvis fradrag og
kreditnota. Ingen ny valutaberegning, avgiftsmotor eller bokføring.
Faktisk avgiftsgrunnlag holdes adskilt fra regnskapskostnad når kursene avviker.
Se saft.md for kilder, prøver og fortsatt avgrensning. Native betalings-/
valutabilag og alle GL-ID-er følger filen. Frakt, kvartal, import og
kapitalisering er fortsatt åpne eksportgap; fullstendige konto-/koderegistre
og årsgrunnlag må også kvalifiseres før samlet SAF-T-aksept. EHF følger fortsatt
etter SAF-T og ENK/årsavslutning med faktisk levering, status og kvittering.

## SAF-T: direkteført inngående import-MVA, 0.4.23

Kode 14/15 gjenbruker native Journal Entry og bokførte MVA-linjer med retning,
reversering og kansellering. Offisiell dokumentasjon har uttrykkelig unntak for
plasseringen på MVA-kontoen. Adapteren trenger ingen ny beregning eller skjema.
Native eksport/GL-avstemming, feiltilfeller og privat XML prøves igjen etter
restore. Full SAF-T er fortsatt åpent, inklusive kvartal/importgrunnlag,
fullstendige registre, lager/frakt/driftsmidler og årsavslutning. EHF følger
videre med faktisk levering, status, feil og kvittering.

Importkvalifiseringen er gjenåpnet: de tidligere bilagsprøvene lagrer grunnlag
som metadata uten egne grunnlagsposteringer. Skatteetatens importveiledning
krever bokført grunnlag. Se vat-import.md og saft.md. Prøv ordinære native
Journal Entry før eventuell tilpasning; ikke konstruer GL-poster i eksporten
eller endre historiske bilag ved oppdatering. Dette gapet er ikke løst i 0.4.23.


## SAF-T: kjerneposteringer med begge beløpsretninger, 0.4.24

Kjernens ordinære sammenslåing av like kontolinjer kan gi én GL-rad med både
debet og kredit. Den gjenbrukte XML-byggeren måtte tilpasses SAF-Ts valg av
beløpsretning per linje. Begge bokførte sider gjengis med samme native GL-ID,
uten nettoberegning, nye posteringer eller endring av Accounts Settings.
NOK uten TaxInformation kvalifiseres først; import/kvartal og samlet valuta
krever fortsatt egen mapping. Se saft.md og native restore-prøven.

SendRegning er valgt EHF-leverandør. Se ehf.md for skillet mellom faktura-API
og mulig transport av ferdig EHF, samt den nyere EDocument-generatoren som
allerede håndterer betalt beløp og kreditnotareferanse i faktisk kjerneprøve.
Disse funksjonene skal gjenbrukes; ingen ny faktura-/UBL-motor er bestilt.
Faktisk SendRegning-grensesnitt og levering/status/kvittering er fortsatt åpne.

## Importgrunnlag: ordinær kjerneføring

Kjerneprøven for import er utvidet med faktiske, balanserende grunnlagsføringer
på ordinær Journal Entry. Kostnadseksempler for 81–84 prøves med sammenslåing av
kontolinjer både av og på, 25/15 prosent og fullt/delvis/intet fradrag.
Original, native reversering og kansellering beholder faktiske hovedboksrader;
MVA-grunnlaget dobbelttelles ikke. Den eksisterende EUR-vare-/LCV-kjeden får
også bokført deklarasjonsgrunnlaget uten å endre netto lagerkost eller MVA.
Se vat-import.md for korrekt normalføring og avgrensning. Ingen produktkode,
nye felt, avgiftsberegning eller historiske bilag endres av denne kvalifiseringen.
SAF-T 81–84 krever fortsatt eksportmapping av begge avgiftssider, dokumentert
fradragsandel og native kansellering; ikke konstruer posteringer i eksporten.


## SAF-T: innførsels-MVA 81–84, 0.4.25

Kjernens ordinære bilag beholder grunnlag og begge avgiftsbeløp; gapet var
SAF-T-plassering på riktig bokført side og dokumentert fradragsandel i BaseRate.
Eksisterende prosentmetadata gjenbrukes nå på Journal Entry Account sin utgående
innførsels-MVA-linje, uten ny beregning. Eldre andeler gjettes ikke. Eksakt native
reversering av eldre bilag med ukjent andel beholdes, men perioden kan ikke
SAF-T-eksporteres før nødvendige metadata er dokumentert og registrert.

Kvalifiseringen gjelder NOK-kostnadsbilag med én grunnlagskonto, 25/15 prosent,
fullt/delvis/intet fradrag, begge sammenslåingsvalg og native reversering/kansellering.
Vanlig Journal Entry-kansellering bygger brutto motposter fra bilagslinjene;
originalens sammenslåtte GL-rad medfører ikke i seg selv et manglende grunnlag.
Faktisk manglende grunnlag avvises uten erstatningsposteringer. Eksportert restore
skal kontrollere XML, GL-ID-er, bruttobeløp, dimensjoner og metadata igjen.

Se saft.md og vat-import.md. Øvrig import/lager/LCV/flere grunnlagskonti/valuta,
kvartalsbilag, fullstendige masterregistre, driftsmidler/frakt/årsavslutning og
2027-kvalifisering gjenstår før samlet SAF-T-aksept. ENK/årsgrunnlag og faktisk
SendRegning EHF-levering, status, feil og kvitteringer følger videre.


## SAF-T: fullstendig kontoregister, 0.4.26

Native Account og Data Export inneholder allerede hele kontoplanen. Adapteren
og den gjenbrukte byggeren filtrerte tidligere masterregisteret til kontoer med
hovedboksposter. Rettelsen leser hele foretakets ordinære kontoregister med
native tilgangskontroll, inklusive grupper og ubrukte/deaktiverte/historiske
kontoer. Ingen ny kontoplan, felt, saldo- eller posteringsmotor.

Ubrukte kontoer uten årskobling gjengis med NA/NA og nullsaldo. Oppgitte koblinger
kontrolleres, og kontoer i hovedbokskilden krever fortsatt gyldig årskobling.
Duplikate ID-er eller tilgang til bare deler av kontoplanen skal ikke gi en
ufullstendig eksport. Native eierprøve, hovedboksavstemming og eksportert restore
inngår i kvalifiseringen. Se saft.md og runtime-saft-accounts.py.

Fullstendig avgiftsregister kvalifiseres som neste del, ut fra lagrede maler og
historiske koder uten antatte satser/fradragsandeler. Øvrige import-/kvartals-/
lager-/frakt-/driftsmiddel-/års- og 2027-gap gjenstår før samlet SAF-T-aksept.
ENK/årsgrunnlag og SendRegning EHF med faktisk levering, status, feil og kvittering
følger videre etter planen.


## SAF-T: lagret avgiftsregister, 0.4.27

Native Item Tax Template og historiske kildebilagslinjer har allerede koder,
satser og fradragsmetadata. Eksporten leser disse med ordinær foretaks-/read-
kontroll og gir hele uttrekket til samme gjenbrukte TaxTable-bygger. Ingen ny
avgiftskodedokumenttype, database, beregning eller hovedbok.

Ubrukte og deaktiverte maler og historiske klassifiseringer beholdes. Samme kode
kan ha flere lagrede nominelle satser; dagens definisjon erstatter ikke eldre
verdier. Manglende sats utelates som valgfri opplysning, uten beløpsberegning.
Ukjent importandel 81/83 avvises også på historiske kilder; den settes ikke til
100 eller null. Nye registerdata åpner ingen ukvalifiserte transaksjoner.
Se saft.md og runtime-saft-tax-catalog.py for native prøver, tilgangskontroll,
fradragspresisjon, hovedboksavstemming og eksportert restore.

Øvrige SAF-T-gap gjelder fortsatt kvartalsbilag, lager/LCV, flere importgrunnlag,
frakt, driftsmidler, årsslutt og 2027. Deretter følger ENK/årsgrunnlag og faktisk
SendRegning EHF-levering, status, feil og kvitteringer som avtalt.


## Kvartalsbilag: kildeprøve før SAF-T-mapping

Eksisterende kvartalsprøve utvides med kildebilagslinjer og faktisk brutto GL
på de genererte differansebilagene, og samme kontroll etter eksportert restore.
Tjenestebeløpet er bokført på leverandørfakturaen; kvartalsbilaget bokfører bare
MVA-kostnad og utgående MVA. BASE-metadata skal ikke bli fiktive GL-poster.
Neste mapping må avklare plasseringen av 87/89, sammenhengen med de ordinære
kildene og ørekorreksjoner uten å fordele eller beregne ny MVA i eksporten.
Se saft.md. Produktversjon og eksportavgrensning er uendret av kildeprøven.


## SAF-T: ordinære kvartalskilder uten belastet MVA, 0.4.28

Den eksisterende kode-0-mappingen gjenbrukes nå for NOK-kostnadsfakturaer med
kvartalsmarkør. Tidligere ble markøren avvist selv om grensen ikke var passert
og ingen MVA var bokført. Ingen ny avgiftsberegning, kodeomskriving eller hovedbok.
Native kjøp 1 500, delkreditnota 500, betaling/refusjon og eksportert restore
kvalifiseres i runtime-saft-quarterly-source.py. Når et faktisk kvartalsbilag
oppstår, skal eksporten fortsatt avvises konkret. Det gir ikke skjult bortfall
av MVA. Neste avklaring gjelder lovlig plassering av 87/89 på grunnlagspostene;
MVA-kostnaden alene skal ikke gis oppdiktet grunnlag eller brukes til ny MVA-
fordeling. Resterende SAF-T, ENK/årsgrunnlag og SendRegning EHF videreføres.


## SAF-T: leverandørkostnad ved import, 0.4.29

Eksisterende kjøpsflyt lagrer allerede kodene 20/21/22 uten belastet MVA.
Adapteren gjenbruker nå fakturamappingen for ordinære NOK-kostnadsfakturaer,
kreditnota, betaling og refusjon. TaxBase utelates: leverandørkostnaden er
ikke deklarasjonsgrunnlaget. Ingen nye felt, beregning eller kjerneendring.
Native kjøp1200/delkredit400 for hver kode, eksakte GL-ID-er/bruttobeløp,
XML og eksportert restore inngår i kvalifiseringen. Valuta, lager/varemottak,
frakt, driftsmidler og kvartalsbilag åpnes ikke av endringen.

Kvartalsprototypen er ikke generelt kvalifisert. Native øreendring kan gi
rapportgrunnlag2000.02 mot lagret bilagsgrunnlag2000.01 uten nytt MVA-bilag.
Ved terskelreversering viser rapporten gjeldende kode0 mens faktiske
kvartalsbilag fortsatt har historisk kode87. Kjernefakturareferanser på
Journal Entry Account kontrollerer reskontro/betaling og skal ikke brukes
på MVA-kostnadslinjer ved å omgå disse kontrollene. Eksporten må fortsatt
bevare faktisk hovedbok og unngå rekonstruksjon ved hjelp av tidsstempler.
Øvrig SAF-T, ENK/årsgrunnlag og SendRegning EHF videreføres etter planen.


## SAF-T: importkostnader i EUR, 0.4.30

Native valutaføring og eksisterende SAF-T valutagjengivelse gjenbrukes for
kode20/21/22 i ordinære EUR-kostnadsfakturaer. Ingen ny omregning eller
MVA-beregning. Dokumentert gap: adapteren avviste allerede støttede
kostnadskoder bare på grunn av fakturavalutaen. EUR120/40 kjøp/delkredit
ved kurs10, native NOK1320/440 betaling/refusjon ved kurs11 gir netto
kurstap80 per kode. Eksakte GL-ID-er, NOK-/valutabeløp, koder, null MVA,
utelatt deklarasjonsgrunnlag og privat XML kvalifiseres før/etter restore.
Øvrige valutaer, lager/varemottak, frakt, driftsmidler og kvartalsbilag
åpnes ikke av denne endringen. SAF-T/ENK/SendRegning EHF videreføres.


## SAF-T: mottak uten lagerføring, 0.4.31

Eksisterende native Purchase Receipt/make_purchase_invoice gjenbrukes for
kostnadskodene20/21/22 i NOK/EUR. Mottaket skal ikke ha GL; kostnaden
føres på fakturaen. Adaptergapet var ubetinget avvisning av mottakslenken.
Ingen ny mottaks-/lager-/avgiftsmotor eller felt. Faktisk kilde og linje
leses med ordinær tilgang; lager, driftsmiddel, deklarasjonskode85 og
andre ukvalifiserte mottak avvises. Direkte og mottakskoblede kjeder,
kreditnota/betaling/refusjon, native fakturakansellering, avvisning av
lager/kode85/manglende lesetilgang og eksportert restore kvalifiseres.
Kvartalsbilag, faktisk lager/LCV, frakt, driftsmidler, årsslutt og2027
gjenstår før samlet SAF-T-aksept, deretter ENK/årsgrunnlag ogSendRegningEHF.

## SAF-T: lagerførte importkostnader, 0.4.32

Kjernen håndterer allerede Update Stock, LCV, retur, betaling, valuta og
lagerrepostering. Eksportgapet var ubetinget avvisning av lagerfakturaer.
En lesekobling bruker faktiske GL-/lagerkilder for importkostnadskodene20–22
i NOK/EUR, én felles kode og én bokført lagerkonto per faktura. Ingen ny
verdsetting, beregning, fordeling, bokføring eller kjerneendring. Uferdig
native repostering må fullføres av kjernen før eksport; eksporten starter
ikke jobber. Lesetilgang til lagerkildene kontrolleres med ordinære rettigheter.

Native kjøp, LCV, delretur, betaling/refusjon, valutadifferanse, faktura-/LCV-
kansellering, flere varelinjer og perioder er prøvd. Blandede koder, flere
lagerkontoer og begrenset radtilgang avvises. Eksakte GL-/SLE-kilder, valuta
og privat XML kontrolleres etter eksportert backup/gjenoppretting. Øvrig
lager-/mottaks-MVA, kvartalsbilag, frakt, driftsmidler, årsslutt og2027
gjenstår, deretter ENK/årsgrunnlag og EHF via SendRegning.

## SAF-T: frakt i eksisterende fakturaflyt, 0.4.33

Standard frakt som tjenestelinje med vanlig Item Tax Template fungerer med
eksisterende eksport, kreditnota, betaling og refusjon. Denne flyten beholdes.
Det dokumenterte gapet gjelder kjernens bokførte Actual-tillegg: adapteren
avviste dem selv om beløp og avgiftsgrunnlag allerede finnes per varelinje.
Eksisterende fakturamapping leser nå disse detaljene for NOK-kjøpsfaktura
med én vare-/tjenestelinje, samme kostnadskonto og samme avgiftsbehandling.
Ingen ny avgiftsberegning, fordeling, bokføring, felt eller fraktregistrering.
Historiske bilag omskrives ikke til tjenestelinjer for å kunne eksporteres.

25/15/12 prosent med fullt/60 prosent/intet fradrag, native delkredit,
betaling/refusjon, kansellering og eksportert gjenoppretting kvalifiseres.
Manglende metadata og ukvalifiserte avgifts-/konto-/linjekombinasjoner avvises.
Øvrig SAF-T, ENK/årsgrunnlag og SendRegning EHF videreføres.

Samme levering korrigerer nominell importsats i SAF-T: kode21/22 skal
vise 25/15 prosent i TaxInformation og TaxTable, også når selve
leverandørkostnaden har null MVA og ikke har deklarasjonsgrunnlag.
Tidligere eksport brukte feilaktig null som nominell sats. Korreksjonen
følger Skatteetatens kodeoversikt og eksempel i generell dokumentasjon
1.40 side33–34. Native maler, MVA-beregninger, leverandørbeløp og hovedbok
endres ikke. Eksisterende NOK/EUR-, mottaks- og lagerprøver verifiserer
den korrekte satsen sammen med fortsatt null MVA og manglende TaxBase.

## SAF-T: samlet eksport for første omfang, 0.4.34

Se samlet støtteomfang og avgrensninger i [SAF-T-beskrivelsen](saft.md).
Denne leveransen lukker hovedplanens punkt 6 for det avtalte første omfanget:
norsk ENK uten ansatte, NOK og kalenderåret 2026 med kvalifiserte utenlandsforhold.
Tidligere delversjoners gjenstående eksportområder ovenfor er historikk.

Kvartalsgrunnlag gjenbruker eksisterende MVA-spesifikasjon. Native lager,
mottak/fakturaavregning, driftsmidler, avskrivninger, salg/retur, frakt,
primære MVA-bilag og Period Closing Voucher eksporterer sine faktiske GL-poster.
Blandede driftsmiddel-/tjenestemottak bruker faktisk mottakspostering per linje.
Separate deklarasjons-/leverandørgrunnlag, dokumentert fradrag, spesifikasjoner,
lange kildereferanser, native bruker og begge brutto valutabeløpssider bevares.
Ingen kjernefiler, regnskapsberegninger eller bokførte beløp endres.

Det eksisterende fradragsfeltet på bilagslinjer gjenbrukes også for utgående
omvendt tjeneste-MVA 86/88. Nye slike bilag krever dokumentert prosent;
eksakt reversering av eldre ukjent prosent bevarer den ukjente verdien.
Eksporten gjetter ingen prosent og oppretter ingen manglende grunnlagspost.

Teknisk kvalifisering omfatter XSD, alle GL-ID-er og hver bokført beløpsside,
native kilde-/lagerdata, rettigheter, private XML-filer og eksportert
backup/gjenoppretting med migrering. Dette er fortsatt atskilt fra
regnskapsmessig aksept av brukerens faktiske oppsett og kontokoblinger.

Ekstern avhengighet: offisiell grupperingsliste for 2027 er ikke publisert i
det kontrollerte registeret 8. november. Format 1.40 er allerede brukt, men
2026-koder overføres ikke automatisk til et nytt år. Andre foretaksformer,
lønn, særbransjer, alternative regnskapsbøker og egendefinerte dimensjoner
ligger utenfor første omfang og skal ikke erklæres kvalifisert av denne prøven.

Neste produktpunkt er 7: ENK/eiertransaksjoner, forskuddsskatt og årsgrunnlag,
med native periodestenging og tydelig skille mot norske skattemessige regler.
Deretter punkt 8: EHF via SendRegning med faktisk faktura-/kreditnotalevering,
feil, status og kvitteringer. Driftsserveren oppdateres fortsatt bare av
brukeren fra én blokk mot gjeldende origin/main.

## SAF-T-gjennomgang og forenkling, 0.4.35

Påviste gap er manglende bank-/kontaktopplysninger i eksporten, feilaktig
obligatorisk telefon, ubetinget 2026-sperre, unødvendig årlig manuell
kontokobling og for snevre kildekoblinger ved flere grunnlags-/lagerlinjer.
Eksporten leser nå native Bank Account/Bank/Contact med ordinære rettigheter.
Den eksporterer ikke passord eller integrasjonsfelter. Header.Contact beholdes.

357 gjenbrukte koblingsdata for eksakte standardkonti gir standardvalg uten
å skrive til kontoplanen. Egne og omdøpte konti uten entydig standard krever
fortsatt valg. Eksplisitte valg gjelder fra angitt år til neste endring og har
forrang; fremtidige endringer påvirker ikke tidligere års kobling. Ubrukte
konti uten eksplisitt valg beholder NA/NA. Publiserte grupperingskoder valideres.
Den tidligere påstanden om at 2027 må vente på en egen årstallsfil var ikke et
dokumentert formatkrav og er korrigert. Native 2027-kilder kvalifiseres separat.

Flere uttrykkelig klassifiserte grunnlagslinjer kan følge samme MVA-bilag uten
å fordele et samlet MVA-beløp eller gjette linjegrunnlag. Flere lagerkontoer
bruker entydige bokførte kildelenker/dimensjoner; tvetydig historikk avvises.
Periodelås gjelder også endring av MVA-metadata på ikke-MVA-kontolinjer.

Ingen kjernefiler eller regnskapsberegninger endres. Appens eksisterende,
avgrensede klasse-/API-utvidelser er dokumentert presist i saft.md; de er ikke
fjernet der den prøvde kjernen fortsatt har et konkret gap. Ingen nye ENK-
eller EHF-funksjoner innføres før denne korrigeringsleveransen er overført.

Gjennomgangen korrigerer også NA/NA: uttrykkelig valg for interimskontoer som
ikke kan grupperes tillates etter generell dokumentasjon 1.40 side 17, også
med posteringer. Brukte kontoer uten kobling får fortsatt ingen automatisk NA.

## ENK: native eierflyt og bokført årsgrunnlag

Neste del av punkt 7 kvalifiserer eksisterende bokføringsbilag,
leverandørfaktura/oppgjørsreferanse, resultatregnskap, balanse, saldobalanse,
hovedbok og periodeavslutningsbilag. Se [ENK-arbeidsflyten](enk-year-end.md).
Det innføres ingen ny appmodell, rapportberegning, eierside eller skattekalkulator.
Vanlig bruker skal kunne føre innskudd, uttak, privat betalte næringskjøp og
personlig skatt på eksisterende egenkapitalkonti, og avslutte overskudd/tap
uten å miste årsresultatet i de native rapportene. Native lås og rapporttilgang
prøves sammen med SAF-T og eksportert backup/gjenoppretting.

Skattemessige avskrivninger/samlesaldoer, forskjeller og øvrig norsk
næringsgrunnlag er fortsatt et eget gap som må prøves mot kjernen. Denne
delleveransen erklærer ikke hele punkt 7 eller skatteinnsending ferdig.
EHF via SendRegning står fortsatt etter ENK i planen.

## ENK: skattesaldo a/d og næringsgrunnlag, 0.4.36

Native Written Down Value, redigerbar Manual-plan, faktisk avskrivningsbilag,
kansellering og separat Finance Book er prøvd. Bokføringen beholdes i kjernen.
Det dokumenterte norske gapet er samlesaldo og skattefakta som hovedboken ikke
inneholder. Bare den uavhengige a/d-saldoberegningen fra ENK Norge gjenbrukes
med MIT-lisens; prosjektets bokføringsgeneratorer og historikkflater overtas ikke.

**Norske skatteopplysninger** lagrer årets inngående skattesaldo, kontovalg,
fradragsvalg og dokumenterte øvrige forskjeller. **Norsk ENK-grunnlag** leser
native resultatregnskap/saldobalanse og faktiske, daterte GL-/fakturakilder.
Kjøp, kreditnota, salg/retur, native avskrivninger og PCV følger de opprinnelige
arbeidsstedene. Rapporten oppretter ingen posteringer eller lagrede beregningskopier.
Veiledning, faglige kilder, prøvd omfang og avgrensninger finnes i
[skattesaldo og næringsgrunnlag](enk-tax-basis.md).

Den faktiske MVA-prøven avdekket et native avvik med aktivering av tilleggskostnad
på driftsmiddel når løpende lagerregnskap er av. Eksisterende native innstilling
og kontoer løser bokføringen. Appen endrer ikke lagermetoden automatisk, men
hindrer den påviste feilkonfigurasjonen før bokføring og avviser tidligere
direkte kilder der lagret verdsetting ikke stemmer med hovedboken.

`tests/runtime-enk-tax.py` inngår før og etter eksportert backup/gjenoppretting.
Den prøver ordinær regnskapsbruker/lesebruker, kildetilgang, faktisk native
avskrivning/salg/retur, delvis MVA-fradrag, skattesaldo, resultat-/verdiavstemming
og samme resultat etter native årsstenging. Skjemaet migreres gjennom den
ordinære appoppdateringen. Dette gjelder ENK uten ansatte, NOK og 2026 med
a/d; øvrige saldogrupper, personinntekt/formue og skatteinnsending er ikke
erklært ferdig automatisert. Punkt 7 er fortsatt åpent; EHF via SendRegning
følger etter ENK, med faktisk levering/status/kvittering.


## ENK punkt 7: samlet årsgrunnlag, 0.4.37

Punkt 7 er teknisk sluttført for avtalt omfang: ett norsk ENK uten ansatte,
NOK og kalenderåret 2026, med grunnlag til utfylling i Skatteetatens portal.
Full personlig skatteberegning og skatteinnsending er ikke bestilt og er ikke
innført. Årets faktiske underlag og regnskapsmessige aksept er fortsatt egne
oppgaver; grønn CI er ingen generell erklæring om norsk etterlevelse.

**Norsk ENK-grunnlag** samler native resultat/saldobalanse, bokført IB/bevegelse/UB,
131 offisielle årsposter, resultatkorreksjoner, saldo a–j, gevinst-/tapskonto,
eierbevegelser, dokumentert personinntekt og skatte-/formuesverdier før rabatt.
Standard rapporteksport og ordinære private vedlegg brukes. Ukoblede kontoer og
uvurderte årsverdier vises tydelig med de faktiske bokbeløpene; de skjules ikke.
Kontolinjene følger debet minus kredit, mens næringsposter bruker offisielt fortegn.

Kjernen beholder fakturaer, kreditnotaer, betaling, Asset/Manual, hovedbok, PCV,
periodelås og databevaring. Financial Report Template ble prøvd, men utelater
brukte deaktiverte kontoer. Derfor brukes native resultat/saldobalanse som
beløpskilder, med årsspesifikk norsk klassifisering i den eksisterende rapporten.
Den uavhengige personinntektsaritmetikken gjenbrukes fra MIT-lisensiert ENK Norge;
årskontrollere, bokføringsgeneratorer og historikkflater overtas ikke.
Brutto renteavgrensningsgrunnlag holdes adskilt fra netto skjermingsgrunnlag.
2026-skjerming må dokumenteres; appen låner ingen annen års-/aksjonærrente.

Normal native kjøp/salg/retur, utrangering og tilbakeføring er prøvd. For
manuelle driftsmiddelbilag velges skattemessig betydning på de ordinære linjene
før bokføring; faktiske GL-beløp avstemmes uten ekstra bilag. Tomt og
immaterielle rettigheter utenfor saldo bruker native bokføring og dokumentert
årsfradrag. Kontoer som inngår i saldo kan ikke resultatkorrigeres en gang til
som annen balanseforskjell. Dokumenterte lager-/fordringsforskjeller følger
årets endring i verdiforskjellen. Allerede bokført privatandel tilbakeføres ikke dobbelt.

`runtime-enk-core.py`, `runtime-enk-tax.py` og `runtime-enk-annual.py` inngår før
og etter eksportert backup/gjenoppretting/migrering. Testrekken omfatter native
årsavslutning, vanlige roller og kildetilgang, flere individuelle saldoer på samme
konto, null bokverdi ved salg, dokumenterte ikke-saldo-eiendeler, skatteverdi uten
bokverdi/bevegelse, personinntekt, standard CSV og private rapportbytes. Ny native
nettleserprøve viser årsopplysninger/rapport på bokmål uten System Manager.
35 vertstester omfatter satser, grenser, overføringer, fremføring og alle
131 navn/fortegn mot den låste offisielle 2026-kilden.

Se [sluttføring og kjernevalg](enk-completion.md),
[arbeidsflyt og faglige kilder](enk-tax-basis.md) og
[native eieroppgjør/årsavslutning](enk-year-end.md).
Neste produktpunkt er EHF via SendRegning med faktisk levering av faktura og
kreditnota, status, feil og kvitteringer. Ingen EHF-integrasjon er lagt til i denne leveransen.

## EHF: ordinær XML-klargjøring, 0.4.38

EHF via SendRegning er påbegynt etter punkt 7. ERPNext beholder bilag,
fakturanummer, MVA, betaling, hovedbok og private filer. Kjernen har ikke en
norsk UBL-generator eller SendRegning-transport. Eksisterende EDocument-generator
prøves/gjenbrukes som et hash-låst Python-bibliotek; appens egne registre,
arbeidsflater og leverandørintegratorer aktiveres ikke. Ingen kjernefiler eller
eksisterende Pythonpakker erstattes. Se [EHF-valg og avgrensning](ehf.md).

Kunde/faktura får ordinært leveringsvalg og mottakerreferanse. Med EHF valgt
lagres validert XML privat ved bokføring, i et låst standard Attach-felt,
sammen med det faktiske kontrollresultatet. PDF og XML følger native filvern.
Invoice/CreditNote, norsk org-/MVA-identitet, opprinnelig referanse, native
bankkonto, MVA 25/15/12/nullsats/unntatt/ikke-registrert, rabatt, betaling og
NOK/EUR følger eksisterende bilag. Kilo/enheter bruker kjernens EDI-kodeliste;
ukjent enhet gis ingen vilkårlig reservekode. Ingen ny avgifts-/rabattmotor.

UBL XSD og uendrede offisielle CEN-/Peppol 3.0.21-regler brukes strengt; feil
eller manglende regler stopper klargjøringen. `runtime-ehf.py` er koblet inn før
og etter eksportert backup/restore/migrering. `runtime-ehf-browser.cjs` prøver
native felter på bokmål, ordinære roller og privat XML-nedlasting med gjest403.
Det nye native feltskjemaet migreres gjennom eksisterende backup-/oppdateringsrutine.

**EHF er ikke sluttført.** Skjermen viser klargjort, aldri sendt/levert.
SendRegnings ordinære faktura-API utsteder egne fakturaer/numre og er ikke
kvalifisert som ren XML-transport. Offentlig SREST-dokumentasjon beskriver en
mulig transport, men aktuelt tjenestetilbud, endepunkt, tilgang og testmottaker
må bekreftes. Brukeren er spurt om eksisterende aksesspunkttilgang; ingen nøkler
skal sendes i chat/Git. Ingen nettverkssending, leveringsstatus eller kvittering
er kvalifisert. Ikke merk planen som ferdig før denne kjeden er prøvd.
Utenlandske EHF-mottakere, andre valutaer enn NOK/EUR og tillegg i avgiftstabellen
er heller ikke erklært kvalifisert. Serveren oppdateres fortsatt bare av brukeren.

Valuta-/avrundingsprøvene påviste to formatteringsgap i kandidaten som
standardreglene alene ikke avviste: restbeløp i native kundekontovaluta og
registrert avrunding på kreditnota. Lesekopien gir generatoren fakturavaluta
ved bilagets eksisterende kurs og native avrundet kreditbeløp. Ingen
regnskapsbeløp endres. Testen sammenholder NOK-/EUR-kundekonto, delbetaling
og avrundet faktura/kreditnota med de faktiske native bilagsbeløpene.


## EHF videreføring: Recommand, 0.4.39

Brukeren valgte Recommand 8. desember 2026, med samme fakturanummer og ingen
fast leverandøravgift. SendRegning-valget tidligere i dokumentet er erstattet.
Det finnes ennå ingen Recommand-konto. Ingen nøkkel, registrering, abonnement,
produksjonssending eller serverhandling er utført.

Prilk-klienten ved 074617cb2876e7ecfae29fc0c57904c72e67a77c gjenbrukes som låst
Python-bibliotek med en liten tilpasning til dagens API. Full appinstallasjon
ville innført parallelle EDocument-arbeidsflater og har dokumenterte transportgap;
se vurderingen, konfigurasjonen og begrensningene i [EHF-planen](ehf.md).
Ingen ny faktura-/XML-/avgiftsmotor eller webhook er laget. Native Company
Password-felt, eksisterende private XML-filer, Integration Request og private
kvitteringsvedlegg brukes. Normal faktura/kreditnota har sending og statusoppslag.

Tidsavbrudd og manglende dokument-ID er ukjent utfall, aldri automatisk ny sending.
En vedvarende referanse på kildefakturaen blokkerer også etter native loggopprydding.
Playground er merket som test og er ikke en faktisk produksjonslevering.
Faktisk leverandørtest krever at brukeren oppretter gratis konto og playground;
API-nøkler skal settes i ERPNext og aldri sendes i chat eller lagres i Git.
EHF er fortsatt ikke samlet ferdig før ekte levering av faktura/kreditnota,
status/feil og kvitteringer er kvalifisert.

## Kladdens organisasjonsnummer, 0.4.40

Brukeren har nå opprettet Recommand-konto og playground med Peppol Test Network.
Faktiske sendeforsøk fikk HTTP 422. Recommand viser at identitetskontrollen
lyktes, men nettverksaktivering feilet; samme melding er opplyst i produksjon.
Leverandøravklaring avventes. Ingen faktisk levering eller produksjonsaksept
er bekreftet. Ikke fortsett med tilfeldige testnumre eller blinde sendeforsøk.

Bestilt retting av kundens organisasjonsnummer gjelder fakturakladder. Kjernens
`tax_id`/`fetch_from` oppdaterer verdien ved lagring; kun skjermoppdatering ved
åpning/kundeendring tilføyes med ordinært Frappe-oppslag. Ingen kjerneendring,
ny feltmodell eller lagringsfunksjon. Bokførte/kansellerte dokumenter og
bevarte XML-filer endres ikke. Se prøver og avgrensning i docs/ehf.md.
Recommand er eneste aktive transport; flere leverandører er mulig gjennom
samme ferdige XML, men er ikke bestilt implementert i denne rettingen.

## PDF-original med EHF, 0.4.41

Brukeren har bekreftet sendt og mottatt faktura i Recommands playground med
samme ERPNext-nummer. Leverandørens fakturavisning var engelsk: PDF-originalen
fra ERPNext manglet i XML. Nå bygges akkurat den allerede lagrede private
PDF-en inn som standard UBL-vedlegg ved bokføring, også for kreditnota.
Kjernens utskriftsspråk og nummer beholdes; ingen ny renderer, filmodell eller
skjemaendring. Gamle originaler/sendeforsøk omskrives ikke. Se docs/ehf.md.

Leverandøren har korrigert sin Norge-veiledning: ELMA Test krever et kjent,
eksisterende organisasjonsnummer. Ikke prøv tilfeldige syntetiske mottakere
på Peppol-testnettverket. Brukerens eget foretak er tilgjengelig som mottaker
i playground. Produksjonsmottak venter fortsatt på frigivelse hos tidligere
aksesspunkt; sending alene kan verifiseres uten å flytte mottak. Faktisk mottatt
PDF og kreditnota må fortsatt prøves av brukeren etter oppdatering.

## Kundeland og betalingskonto, 0.4.42

Brukeren har oppdatert og bekreftet at fakturaens PDF fulgte med, og deretter
at kreditnotatesten fungerte. Dette gjelder playground; produksjon er ikke
kvalifisert av disse prøvene.

Brukeren bestilte norsk kontonummer til norske kunder og IBAN til utenlandske.
Eksisterende EHF-bankvalg beholdes, men fakturaens valgte native kundeadresse
bestemmer formatet: Norway velger BBAN først, ellers IBAN. For norske kunder
er IBAN reserve hvis BBAN mangler; utenlandske krever IBAN. Språk/valuta er
ikke land. Ingen nye felter eller kjerneendring. Kreditnota bruker samme flyt;
bevarte originaler og gamle forsøk endres ikke. Den eksisterende avgrensningen
for utenlandsk EHF beholdes; bankvalget alene kvalifiserer ikke utenlandslevering.
Se docs/ehf.md og den native faktura-/kreditnotaprøven i runtime-ehf.py.

## Utenlandsk EHF, 0.4.43

Brukeren bestilte videre kvalifisering med kjernen først. Den låste
EDocument-generatoren brukes for utenlandsk adresse, elektronisk adresse,
VAT-mapping og G-eksportkategori. Bare kandidatens to eksisterende Customer-
felt gjenbrukes, med native Common Code/EAS-valg; ingen EDocument-arbeidsflate
eller ny faktura-/avgifts-/valutamotor installeres. Offisiell 3.0.22-hotfix og
EAS-liste er låst med kildehash. Se docs/ehf.md for gap, oppsett og avgrensning.

Native prøver dekker SE/DK/BE/NL/DE/GB/US/HK, NOK/EUR/SEK/DKK/GBP/USD, O/S/G,
MVA-kode 52 fra eksisterende eksportmal, native delbetaling/delkreditnota,
IBAN/BIC, valgfritt utenlandsk postnummer, bevarte PDF-/XML-originaler,
ordentlige brukerroller, native kundeskjerm og uendret Recommand-transport.
Kjernen krever vanlig valutakonto eller eksisterende flervalutainnstilling;
appen endrer ikke regnskapspreferansen. Skjemaendringen migreres med den
eksisterende backuprutinen og eksportert restore/migrering.

Dette er teknisk kvalifisering. Ekte utenlandsk mottakerlevering/innlesing av
faktura og kreditnota er ikke bekreftet, og ingen syntetisk mottaker er sendt
til Peppol av Codex. Mottakeren må være registrert for riktig BIS-profil og
dokumenttype. Ikke lov produksjonsaksept, PINT, XRechnung eller lokale profiler
basert på disse prøvene. Ingen omskriving av gamle originaler eller forsøk.
