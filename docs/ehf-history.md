# Historiske EHF-vurderinger – til og med 0.4.43

Gjeldende valg og oppsett står i [EHF-veiledningen](ehf.md). Dette arkivet er
historikk; tidligere SendRegning-valg og åpne tester er ikke dagens status.

# EHF: videreføring og aksept

EHF er uttrykkelig videreført i bestillingen 28. oktober 2026. Det følger etter
SAF-T og ENK/årsgrunnlag, før samlet sluttkontroll. **0.4.38 klargjør EHF-XML på den ordinære fakturaen; transport og faktisk
levering via SendRegning er fortsatt ikke kvalifisert.** Bevar eksisterende faktura, kreditnota,
nummer, regnskap og private dokumentoriginaler som kilder.

## Gjeldende format og eksisterende løsninger

[DFØs EHF-veiledning](https://www.anskaffelser.no/verktoy/veiledere/ehf-fakturering)
beskriver EHF-fakturering 3.0 og fakturering til staten.
[Peppol BIS Billing, mai 2026](https://docs.peppol.eu/poacc/billing/3.0/)
er produksjonsgrunnlaget undersøkt 28. oktober; utgave 3.0.21 ble obligatorisk
17. august 2026 ifølge [utgivelsesnotatene](https://docs.peppol.eu/poacc/billing/3.0/release-notes/).
November 2026-utgaven på testområdet er ikke valgt som produksjonsstandard.
Både UBL Invoice og UBL CreditNote samt norske regler skal kvalifiseres.

Kjernen har elektronisk fakturering for andre land. Det er ikke dokumentasjon
på norsk EHF; italiensk fakturaformat skal ikke omdøpes til EHF.
Disse eksisterende tilleggene undersøkes før eventuell ny adapter:

| Kandidat | Undersøkt støtte | Åpent før valg |
| --- | --- | --- |
| [Peppol 4 ERPNext](https://github.com/Grynn-GmbH/peppol_4_erpnext/tree/9efe16be5ab5d2a338fe3612ecfc02344b45f382) | Integrasjonsflagg og eksternt opplegg for overføring. | Faktisk format, transportavhengigheter, SendRegning-støtte og v16-prøve. Et flagg er ikke levert dokument. |
| [Peppol Connect](https://github.com/maasanto/peppol-connect/tree/3bd618b237bfad1cf659c5445eeccb34b829076c) | Generisk leverandørgrensesnitt, asynkron sending, status og webhooks; Recommand-adapter. | Ingen SendRegning-adapter funnet i denne revisjonen. Sending importerer `get_einvoice` fra eu_einvoice; format og avhengighetsversjon må prøves samlet. |
| [European e-Invoice](https://github.com/alyf-de/eu_einvoice/tree/b4b66b468bf32371c2f5d7be9b28a738d0ba94d7) | README avgrenser til CII/Factur-X/ZUGFeRD, også XRechnung. | UBL og Peppol-transport er uttrykkelig utenfor omfanget i denne revisjonen. Det kan ikke uten videre installeres som norsk EHF-løsning. |
| [European e-Invoice Peppol-fork](https://github.com/prilk-consulting/eu_einvoice_peppol/tree/eff09ff5e4b4cb80b026a093cf42f03bfaa40276) | Oppgir UBL 2.1 for Peppol, og har UBL-skjemaer; appmetadata tillater Frappe/ERPNext 15–16. | Faktisk v16-/Python 3.14-installasjon, vedlikehold, låste avhengigheter, kreditnota og norske valideringer må prøves. Dette er en konkret gjenbrukskandidat før en ny UBL-bygger vurderes. |

Dette er kildeundersøkelse, ikke full installasjons-/nettverksprøve av tilleggene.
Kandidatene i denne tabellen er ikke innført som produktavhengigheter.
Nyere EDocument gjenbrukes som Python-bibliotek i 0.4.38, se nedenfor.

## SendRegning og transport av ferdig EHF

**SendRegning er valgt EHF-leverandør.** ERPNext skal fortsatt utstede faktura,
kreditnota og nummer og føre regnskapet. Bruk SendRegning til levering av de
ferdige dokumentene når et egnet grensesnitt er kvalifisert.

[SendRegnings integrasjonsside](https://www.sendregning.no/tjenester/integrere-fakturasystem/)
viser til deres [API-dokumentasjon](https://sendregning.github.io/).
Det ordinære [faktura-API-et](https://sendregning.github.io/api/invoices/issue-and-send/)
oppretter faktura, tildeler eget fakturanummer og oppretter reskontroposter.
Det er derfor ikke kvalifisert som ren overføring av allerede bokførte ERPNext-
fakturaer. Eksisterende F/K-nummer, beløp og originaler må bevares i hele kjeden.

Et mulig separat transportgrensesnitt er [SREST](https://ap.unit4.com/rest.html),
med [SendRegning som oppgitt kontakt for produksjonstilgang](https://ap.unit4.com/connect.html).
Det beskriver opplasting av ferdig XML, mottakeroppslag og senere status med
leveringstidspunkt og transport-ID. Dokumentasjonen for aksesspunktet angir eget
testnettverk; det ordinære faktura-API-et angir at det ikke har testmiljø.
Aktuelt tjenestetilbud, endepunkt og kontotilgang må bekreftes før tilkobling.
En vanlig SendRegning-konto er ikke i seg selv dokumentasjon på SREST-tilgang.
Ingen sending, kontooppdatering eller faktisk levering er prøvd.
Tilgangsopplysninger skal forbli private og ikke legges i Git, chat eller logger.

## Nyere UBL-gjenbruk prøvd før egen kode

[EDocument](https://github.com/prilk-consulting/edocument/tree/d77529b20e49d0dec5491d53ef7bd39f0e7d570d)
og [EDocument Integration](https://github.com/prilk-consulting/edocument_integration/tree/44e959a82071a04a3127be84364320eb0e4b5316)
er nyere GPL-3.0-kandidater fra samme utvikler som Peppol-forken. Metadata og
README omfatter ERPNext 16/Python 3.14. Det er ikke ferdig installasjonsaksept.
Integration har leverandørgrensesnitt; SendRegning-støtte er ikke funnet i den
undersøkte revisjonen. I 0.4.38 brukes en nyere låst EDocument-revisjon som Python-bibliotek;
Frappe-appene og deres leverandørintegrasjoner aktiveres ikke.

Den nyere eksisterende generatoren er faktisk prøvd direkte mot native,
syntetisk faktura på 1 250, native betaling og native kreditnota. Den gjengir
allerede betalt beløp 1 250 / til betaling 0, positiv kreditnota 1 250 og
originalreferanse. Disse funksjonene skal gjenbrukes fremfor å skrives på nytt.
Med komplett adresse-/deltakeroppsett, eksplisitt mottakerreferanse og tilpasset
MVA-identifikator på en lesekopi består prøvefilene UBL XSD og CEN-reglene;
Peppol-kontrollen gir bare varselet om Foretaksregisteret. Det varselet skal
vurderes etter foretaksform, ikke legges blindt til alle ENK.

Påvist norsk adaptergap: registrert `company_tax_id` for skjerm/PDF inneholder
organisasjonsnummer og MVA-merking, mens EHF trenger identifikator på formen `NO<organisasjonsnummer>MVA`. Native kreditnotakopiering bevarer heller ikke automatisk `po_no`;
den nyere kandidaten bruker dette feltet som referanse. Normal mottakerreferanse,
norsk avgiftsmapping og betalingskonto må derfor kvalifiseres før integrasjon.
Alle beløp og bokføring i prøven kom fra ERPNext; ingen faktisk nettverkssending.
Full appinstallasjon, øvrige MVA-satser/fritak, valuta, rabatter/frakt og
rettigheter/gjenoppretting gjenstår. UBL-prøvene er grunnlag for gjenbruk,
ikke ferdig EHF-leveranse.

En transportkvittering fra aksesspunktet må skilles fra mottakers eventuelle
forretningsmessige svar. Peppol-utgaven har en valgfri faktura-med-svar-profil,
med egen SMP-registrering. Et slikt svar skal ikke loves for alle mottakere;
profil og mottakers kapasitet må faktisk avklares og prøves.

## Leveranse som må bestå før EHF er ferdig

1. Prøv aktuelle eksisterende tillegg og deres XML-utdata på den låste kjernen.
   Dokumenter konkret gap før valg av minste norske tilpasning/transportadapter.
2. Knytt korrekt organisasjons-/deltaker-ID, adresser, mottaker-/ordrehenvisning,
   betalingsopplysninger og norske MVA-behandlinger til eksisterende fakturafelt.
   Normal faktura og kreditnota skal være kilden; ingen ny fakturaflate eller
   egen avgiftsberegning.
3. Prøv registrert og ikke-registrert selger, aktuelle satser, rabatter/frakt,
   avrunding og kreditnota med originalreferanse. Valider faktisk XML med UBL
   XSD, EN 16931 og gjeldende Peppol-/norske regler.
4. Send syntetisk faktura **og kreditnota** gjennom faktisk testnettverk til en
   avtalt testmottaker. Knytt meldings-ID og faktisk rapport/kvittering til
   kildebilaget ved hjelp av eksisterende integrasjons-/filfunksjoner der de passer.
5. Prøv ukjent mottaker, formatavvisning, transportfeil, timeout med ukjent utfall
   og ny forespørsel. Ikke send samme faktura to ganger ved blind gjentakelse.
   Vis norske tilstander med ærlig skille mellom kø, sending, levering og feil.
6. Prøv rettigheter, hemmelighetshåndtering, bevaring og backup/gjenoppretting
   med ordinær eier. Deretter kommer samlet sluttkontroll og driftsveiledning.

Produksjonsaktivering og faktiske serverhandlinger utføres av brukeren gjennom
leverte blokker. En testkonto eller grønn CI alene betyr ikke at EHF er ferdig.

## Arbeid 15. november: minst mulig gjenbrukstilpasning

Kjernen er kontrollert i den låste versjonen: den har Code List/Common Code,
vanlige faktura-/ordre-/betalingsfelt, File og Integration Request, men ingen
norsk UBL-generator/SendRegning-transport. De funksjonene skal beholdes.
EDocument ved `7e198be741eefd0b63f949e8494bf4c3496b744f` har en gjenbrukbar
Peppol-generator og XML-verktøy. Disse prøves som Python-bibliotek uten
`bench install-app edocument`: appens egne arbeidsflater, automatisk sletting/
regenerering av XML og integrasjonshistorikk innføres ikke.

Konkrete adaptergap før implementasjon: norsk endpoint/organisasjons- og
MVA-identifikasjon, selvstendig mottakerreferanse adskilt fra ekte ordrenummer,
betaling til den native valgte firmabankkontoen og kobling fra de eksisterende
norske MVA-valgene. Den leverte bibliotekvalidatoren har eldre regler og kan
behandle hoppet-over-validering som et varsel. Norsk sending må bruke
obligatorisk XSD/CEN/Peppol-validering mot låste gjeldende artefakter, uten slik
fallback. Generator/format gjenbrukes; ingen ny faktura- eller avgiftsmotor.

Tilgang til transport av ferdig XML må avklares separat. Vanlig SendRegning-API
utsteder egne fakturaer og er ikke en erstatning for denne transporten.
Klargjort XML er ikke sendt eller levert EHF. Faktisk nettverkstest krever
bekreftet aksesspunktkonto og avtalt testmottaker.

## Klargjøring i ordinær faktura (0.4.38)

På kunden kan **Leveringsmåte for faktura** settes til EHF og kjøperens
**EHF-mottakerreferanse** oppgis. Valget følger en ny faktura; Standard kan
fortsatt velges på kladden. Det faktiske bestillingsnummeret beholdes i ERPNexts
ordinære bestillingsfelt. Kreditnotaen følger den opprinnelige fakturaen.

Ved bokføring genereres Invoice/CreditNote fra en lesekopi av ERPNext-bilaget.
Den lagres privat i det låste, ordinære vedleggsfeltet **EHF-fil**, sammen med
et privat valideringsresultat. Kontrollene omfatter standard UBL 2.1 XSD og de
uendrede offisielle CEN-/Peppol-reglene for produksjonsutgave 3.0.21.
Manglende regler, ugyldig XML eller feilbeløp blokkerer bokføringen med EHF valgt.
Vanlig PDF-original og XML beholdes etter betaling, masterdataendring og
backup/gjenoppretting. Ingen historiske XML-originaler etterlages ved migrering.

Kvalifikasjonsomfanget er norsk avsender og mottaker, NOK/EUR, ordinær
25/15/12 %, nullsats, unntatt og ikke MVA-registrert, rabatter, kreditnota og
native betaling. ERPNext fordeler allerede rabatt i `net_amount`/`net_rate`;
generatoren leser disse verdiene og innfører ingen ny rabatt-/MVA-beregning.
Norske unntatte linjer får fritakstekst uten feil henvisning til EUs artikkel 132.
Utenlandske mottakere/eksport, andre valutaer og tillegg/frakt i avgiftstabellen
er foreløpig utenfor EHF-kvalifikasjonen. Frakt som ordinær tjenestevarelinje
følger den samme linje-/MVA-behandlingen som øvrige varer og tjenester.

**Klargjort er ikke sendt.** Ingen sendeknapp, nettverkssending eller
leveringskvittering er innført. SREST-konto, faktisk gjeldende tjeneste/endepunkt
og testmottaker må bekreftes for å fullføre SendRegning-transporten. Bruk ikke
SendRegnings ordinære utstedelses-API som erstatning for ERPNexts fakturaer.

Måleenheter bruker kjernens **Code List/Common Code**, knyttet til aktuell UOM
med den eksisterende UNECE Rec20-listen (`urn:peppol:id:codelist:UNECERec20`).
Uten kobling aksepteres bare den entydige native telleenheten `Nos` som `C62`.
Andre/uklare enheter avvises; kilo og timer blir aldri stilletiende sendt som antall.
Ingen ny kodeliste- eller enhetstabell er innført.

Påvist valutagap i kandidaten: native EUR-faktura 1 250 med norsk kundekonto
har `outstanding_amount=15000` i NOK ved kurs 12. Generatoren merket dette
som 15 000 EUR og balanserte med et kunstig avrundingsbeløp; XSD/Schematron
avviste ikke beløpet. Adapteren må derfor lese restbeløpet i fakturavaluta
med bilagets native konverteringskurs før serialisering. Regnskap og betalings-
beregning blir liggende i ERPNext. Foretakets regnskapsvaluta må være NOK.
Testen krever faktisk 1 250 EUR til betaling uten en oppdiktet avrunding.

Påvist avrundingsgap på kreditnota: native faktura 416,66 avrundes til 417,00;
kreditnotaen bokfører -417,00, mens kandidaten sendte kreditbeløp 416,66.
Lesekopien gir derfor generatoren det native avrundede kreditbeløpet når det
finnes. Generatoren beholder sin eksisterende beregning av UBL-avrundingsfeltet;
ERPNexts bokføring endres ikke. Native kredittotal og EHF-beløp prøves mot hverandre.

## Recommand valgt 8. desember 2026 (0.4.39)

Brukeren har erstattet SendRegning med Recommand. Tidligere leverandørvalg over
 er historikk. ERPNext utsteder fortsatt faktura/kreditnota med sitt eksisterende
nummer. Ingen leverandør får opprette en annen forretningsfaktura eller føre regnskap.

Den eksisterende [Prilk-integrasjonen](https://github.com/prilk-consulting/edocument_integration/tree/074617cb2876e7ecfae29fc0c57904c72e67a77c)
er undersøkt før implementasjon. Dens RecommandAPIClient tar ferdig XML og bruker
Basic Authentication. Full appinstallasjon passer ikke uendret: klienten bruker
eldre `/api/peppol/.../sendDocument`, mangler tidsavbrudd, logger XML ved HTTP-feil
og godtar manglende dokument-ID som `unknown`. Den overordnede appen har egne
EDocument-arbeidsflater/valideringsflyt som ville overlappet vår allerede prøvde
norske XML-klargjøring. Kjernen har fortsatt ingen Recommand-transport.

Minste tilpasning gjenbruker klientens autentisering, XML-payload og resultatstruktur
som hash-låst Python-bibliotek. Ingen `install-app edocument_integration`, nye
EDocument-registre, generator eller offentlig webhook innføres. En avgrenset
klientunderklasse bruker dagens API, faste HTTPS-adresser, tidsavbrudd, ingen
redirects, Idempotency-Key og kontroll av svar/foretak/dokument-ID. Den sender
bytes fra eksisterende privat EHF-fil, aldri regenerering fra senere masterdata.
Normal faktura/kreditnota har knappene **Send EHF via Recommand** og
**Hent EHF-leveringsstatus**. Det skjer ingen automatisk sending ved bokføring.

Foretakets Recommand-felt er på tilgangsnivå 1, og nøkler bruker native Password-
felt/krypteringsnøkkel. Konfigurasjon er avslått som standard. Ingen konto,
abonnementsendring, mottakerregistrering eller nøkkel er opprettet av Codex.
Brukeren har ennå ingen Recommand-konto. [Gratisplanen](https://recommand.eu/en/pricing)
oppgir 25 sendte/mottatte dokumenter samlet per måned, deretter EUR 0,30 per
dokument eks. avgifter, uten fast avgift. Kontroller dette ved opprettelse;
ERPNext velger eller oppgraderer aldri leverandørens plan.

Native **Integration Request** lagrer et sendeforsøk før nettverkskallet. Radlås
og en vedvarende referanse på kildefakturaen hindrer dobbeltklikk, parallelle kall
og ny sending etter at kjernens integrasjonslogg ryddes. Faktiske sendesvar/status
lagres også som ordinære private vedlegg. Ingen ny hovedbok eller historikktabell.
Et ukjent transportutfall tillater ikke blind ny sending, selv om den lokale
transaksjonen avbrytes. Vår stabile idempotensnøkkel sendes også til leverandøren,
men vi antar ikke at leverandøren husker den utover dokumentert levetid.
Hvis forsøket mangler dokument-ID, kontrolleres det hos Recommand før en eventuell
senere kvalifisert gjenopptaksfunksjon brukes; dagens knapp sender ikke på nytt.

Statusoppslag krever samme foretak/dokument og eksakt lagret XML før nytt resultat
godtas. «Levert» betyr aksesspunktlevering, ikke kundens regnskapsmessige godkjenning.
Playground-svar vises alltid med testmerking etter valgt miljø; administrator må
bruke nøklene og Company ID fra riktig team. Ingen automatisk miljøgjenkjenning
eller produksjonslevering er kvalifisert. Faktisk testnettverk og produksjon må
fortsatt prøves med konto, faktura og kreditnota før EHF erklæres ferdig.

### Første oppsett hos leverandøren

1. Opprett konto på [Recommand](https://app.recommand.eu/signup), behold gratisplanen.
2. Opprett **Add playground**, uten Peppol Test Network først. Dette er simulering.
   Opprett testforetak og API-nøkkel/hemmelighet i dette teamet.
3. Lagre disse i ERPNexts Company: miljø Playground, Company ID, API-nøkkel og
   hemmelighet. Aktiver sending bare på det syntetiske testforetaket.
4. Prøv faktura og kreditnota, kontroller nummer, filinnhold og status i begge systemer.
   Vanlig playground er ikke bevis på faktisk levering gjennom Peppol-testnettverket.
5. Kvalifiser deretter ekte testnettverk. Produksjonsforetak, fullmakt/verifisering
   og produksjonsnøkler håndteres i leverandørens ordinære oppsett. Sending alene
   krever ikke flytting av mottak fra en eventuell eksisterende leverandør.

Kilder: [Norsk oppsett](https://docs.recommand.eu/getting-started/norway/business/sending-and-receiving),
[dagens sending og idempotens](https://docs.recommand.eu/reference/sending/send-document),
[statusoppslag](https://docs.recommand.eu/reference/documents/get-document).

## Oppdatert organisasjonsnummer på kladd (0.4.40)

Rapportert gap: etter retting av kunden viste en lagret fakturakladd fortsatt
det gamle organisasjonsnummeret. Standardfeltet `tax_id` er skrivebeskyttet og
har allerede `fetch_from = customer.tax_id`. Utprøving av kjernen bekrefter at
ordinær lagring henter kundens gjeldende verdi; det skal ikke bygges en egen
lagringsfunksjon eller et ekstra organisasjonsnummerfelt.

Den lille skjermtilpasningen henter bare dette standardfeltet med Frappes
ordinære, tilgangskontrollerte `frappe.db.get_value` når en kladd åpnes eller
kunden endres. En endret verdi gjør kladden ulagret; brukeren lagrer normalt.
Tom verdi på kunden tømmer også den gamle verdien på kladden. Svar fra et eldre
oppslag ignoreres hvis dokument, kunde, dokumentstatus eller nyere oppslag er
endret i mellomtiden. Bokførte og kansellerte fakturaer oppdateres ikke.

Native tester dekker oppdatering ved lagring, uendret hovedbok og bevaring av
bokført organisasjonsnummer/EHF-original. Nettlesertesten åpner en faktisk
lagret kladd etter at kunden er rettet, kontrollerer den nye verdien og lagrer
med samme fakturanummer som en ordinær regnskapsbruker. Ingen skjemaendring.

Recommand er fortsatt eneste tilkoblede transportleverandør. Den eksisterende
private EHF-filen er adskilt fra transport og kan brukes med andre aksesspunkter
som tar imot ferdig XML uten å utstede en ny faktura. Flere aktive leverandørvalg
krever en undersøkt og testet tilkobling; de er ikke implementert i denne rettingen.

## Bevarte PDF-originaler i EHF (0.4.41)

Påvist gap: kjernens PDF-utskrift bevares allerede privat ved bokføring, men
EDocument-generatoren ved låst revisjon har ingen vedleggsfunksjon. Recommand
sender rå XML uendret og tilbyr ikke `pdfGeneration` for slik XML. Derfor
fulgte ikke ERPNexts PDF med, og leverandørens egen engelske visning tok over.

Det eksisterende PDF-lagringssteget gir nå den etterfølgende EHF-hendelsen en
midlertidig referanse til akkurat den lagrede File-originalen. Samme filinnhold
bygges inn som standard `AdditionalDocumentReference/Attachment/
EmbeddedDocumentBinaryObject`, med `application/pdf` og faktisk filnavn, før
ordinær XSD-/CEN-/Peppol-validering og bevaring av XML. Både faktura og
kreditnota følger samme flyt. Ingen ny utskrift, filtabell, feltskjema eller
leverandørspesifikk vedleggsløsning. Opplastede vedlegg velges ikke i stedet
for originalen, heller ikke når et filnavn kolliderer.

PDF-språket er dokumentets eksisterende utskriftsspråk ved bokføring; velg
bokmål (`nb`) på kladden for norsk original. Et uttrykkelig valgt annet språk
bevares. Recommands menyer og egen genererte forhåndsvisning styres fortsatt
av leverandøren; kontroller det medsendte PDF-vedlegget eller dokumentpakken.

Endringen gjelder dokumenter som bokføres etter oppdatering. Gamle PDF-/XML-
originaler og sendeforsøk omskrives ikke, og sendte fakturaer skal ikke sendes
på nytt for å endre visningen. En kreditnota som opprettes fra en tidligere
faktura etter oppdatering får sin egen bevarte PDF med, med samme ordinære
kreditnotanummer og referanse til den opprinnelige fakturaen.

Prøvene sammenholder det innebygde innholdet byte for byte med privat File,
kontrollerer norsk tekst og riktig bilagsnummer/originalreferanse, prøver
filnavnkollisjon og krever at PDF mangler-feil aldri regenererer en original.
Transportprøven kontrollerer både faktura og kreditnota med uendret XML og
PDF på både bokmål og engelsk, uten eksternt nettverkskall. Eksportert backup/restore prøver de samme
filhashene. Faktisk mottatt PDF hos leverandøren må prøves i playground.

Kilder: Peppols standardvedlegg for
[faktura](https://docs.peppol.eu/poacc/billing/3.0/syntax/ubl-invoice/cac-AdditionalDocumentReference/cac-Attachment/cbc-EmbeddedDocumentBinaryObject/) og
[kreditnota](https://docs.peppol.eu/poacc/billing/3.0/syntax/ubl-creditnote/cac-AdditionalDocumentReference/cac-Attachment/cbc-EmbeddedDocumentBinaryObject/),
Recommands [rå XML-sending](https://docs.recommand.eu/reference/sending/send-document)
og [dokumentpakke med vedlegg](https://docs.recommand.eu/faq/api-and-development/how-can-i-download-my-documents).

## Betalingskonto etter kundeland (0.4.42)

Bestilt gap: EHF valgte IBAN først for alle kunder, også når norsk kontonummer
var registrert. Kjernen velger allerede riktig firmabankkonto fra fakturaen
eller kundens foretrukne konto; det valget beholdes. Bare prioriteringen av
kontonummerformatet i den eksisterende EHF-adapteren endres.

ERPNext har landet på kundens ordinære Address, ikke som et eget standardfelt
på Customer. Fakturaens valgte kundeadresse bestemmer derfor landet:

- Norge: norsk kontonummer (BBAN) først, IBAN som reserve hvis kontonummer mangler.
- Andre land: IBAN. Manglende IBAN gir en konkret melding; norsk kontonummer
  brukes ikke som reserve for utenlandske kunder.

Språk, valuta og kundens Territory brukes ikke som land. Samme regel gjelder
kreditnota. PDF-en viser fortsatt bankopplysningene fra det eksisterende
utskriftsformatet og sendes uendret. Bevarte PDF-/XML-originaler endres ikke
ved oppdatering av appen eller kundens/bankens grunndata.

Dette utvider ikke EHF-kvalifiseringen til utenlandske mottakere: eksisterende
kontroll av norsk adresse, organisasjonsnummer og kvalifisert MVA-behandling
beholdes. Utenlandsgrenen prøves isolert på faktura-/kreditnotakopier med ekte
native adresse-/bankposter, uten å sende eller godta utenlandsk EHF.
Innenlands faktura og kreditnota i begge språk og NOK/EUR prøves med både
BBAN og IBAN registrert, streng EHF-validering og eksportert restore/migrering.

## Utenlandsk EHF: gjenbruk og påviste gap

ERPNext har allerede Country/Address, Tax ID, bankvalg, valuta, normale
fakturaer/kreditnotaer og kodelistene Code List/Common Code. Den låste
EDocument-generatoren lager utenlandsk adresse og leser sine eksisterende
Customer-felt for elektronisk adresseskjema/adresse. Disse to feltdefinisjonene
kan gjenbrukes uten å installere EDocuments parallelle dokumentarbeidsflater.

Den norske adapteren blokkerte utenlandsadresse, tvang norsk
mottakernummer og avviste eksisterende eksportkode 52. Disse gapene er lukket. Gjenbruk generatoren og native MVA-/valutaflyten; ingen ny beregning
eller gjetting av Peppol-adresse fra land/Tax ID. Mottaker må oppgi registrert
adresse, og den må støtte Peppol BIS Billing 3.0 for faktura og kreditnota.
Eksisterende eksportbehandling kode 52 mappes til G, jf. DFØs veiledning;
utenlandsadresse alene skal aldri velge eller endre norsk MVA-behandling.

Kilder: [EDocument-kandidaten](https://github.com/prilk-consulting/edocument/tree/7e198be741eefd0b63f949e8494bf4c3496b744f),
[DFØs eksportmapping](https://www.anskaffelser.no/node/2842/print),
[offisiell EAS-kodeliste](https://docs.peppol.eu/poacc/billing/3.0/codelist/eas/),
[Peppols regel for eksportkategori G](https://docs.peppol.eu/poacc/billing/3.0/rules/ubl-tc434/BR-G-10/).

### Levert utenlandsflyt (0.4.43)

Customer får kandidatens eksisterende felt **Elektronisk adresseskjema** og
**Elektronisk adresse**, med native Link til Common Code og filtrering på
EAS-kodelisten. Oppgi mottakerens faktiske registrerte skjema og ID hver for
seg, uten «skjema:» i adressefeltet. Norske kunder beholder 0192/orgnr som
standard når disse feltene er tomme; eksplisitt registrert adresse kan også
brukes for norske kunder. Ingen e-postreserve eller gjetting fra kundeland.

Den offisielle EAS-listen legges til som ordinære Code List/Common Code-
poster. Eksisterende koder, beskrivelser, koblinger og standardvalg beholdes.
Vanlige salgs-/regnskapsroller får lesetilgang til referansekodene, ikke
skrivetilgang eller nøkkeltilgang; senere uttrykkelige rettighetsvalg beholdes.
Bare de to gjenbrukte Customer-feltene krever skjemaendring. Migrering følger
den eksisterende backup-/oppdateringsrutinen; eksportert restore kvalifiserer
feltene, originalene, tilgangene og de tidligere sendeforsøkene.

Generatoren bruker valgt native kunde-/avsenderadresse og Country-kode.
Utenlandsk postnummer er valgfritt i BIS; bibliotekets tomme PostalZone
utelates når postnummer mangler. Ingen «DE»-reserve eller oppdiktet postnummer.
Tax ID på utenlandsk kunde brukes som VAT-nummer av EDocument-generatoren
når feltet er fylt ut; registrert elektronisk adresse og VAT-nummer er
forskjellige identifikatorer og skal ikke blandes. Kunder uten VAT-nummer
lar Tax ID stå tomt. Norske organisasjonsnummer beholdes som juridisk ID.

Kode 52 bruker generatorens eksisterende kategori G/VATEX-EU-G; kode 7/O og
ordinære norske behandlinger beholdes. Adressen velger aldri avgiftsfrihet,
EU-intern handel eller omvendt avgiftsplikt automatisk. Bruk ordinær
eksportmal bare når den faktiske leveransen kvalifiserer. Regnskapsføring,
kreditnota, betalingsavstemming, valutakurs og MVA-rapport bruker kjernen og
eksisterende norske behandlinger. IBAN brukes til utenlandsk kunde; eventuell
BIC følger fra det eksisterende SWIFT-feltet på Bank. PDF-originalen endres ikke.

NOK, EUR, SEK, DKK, GBP og USD er prøvd. Kjernen krever ordinært valutaoppsett:
bruk kundekonto i fakturavaluta eller kjernens valg i Accounts Settings for
flere fakturavalutaer mot samme partskonto. Appen endrer ikke dette valget.
Prøven bruker den eksisterende innstillingen uttrykkelig i den syntetiske
instansen og gjenoppretter den etterpå; ingen validering eller FX-motor omgås.

Native faktura/kreditnota er prøvd for Sverige (0007), Danmark (0184), Belgia
(0208), Nederland (0106), og Tyskland, Storbritannia, USA og Hongkong (0088).
Dette er syntetiske format-/arbeidsflytprøver, ikke registrering av testnumre
i Peppol. Prøvene dekker O/S/G, kode 52-grunnlag i MVA-rapporten, delbetaling
og delkreditnota i SEK, norsk/engelsk PDF, ingen doble numre eller sendinger,
native kundeskjerm/kodeoppslag og bytebevaring gjennom eksportert restore.
Recommand-klienten gjenbrukes uendret med mottaker fra XML; faktisk ekstern
sending av disse syntetiske mottakerne foretas ikke.

Kontrollfilene er oppdatert uendret til offisiell **3.0.22-hotfix**, publisert
28. oktober 2026, og samsvarende EAS-liste. SHA256/proveniens ligger i
`ehf_data/source.json`. CEN-filen er uendret. Den kommende 3.1-utgaven er
fortsatt en separat fremtidig oppdatering. Gamle XML-/kontrollresultater
omskrives ikke for å bytte regelversjon.

**Faktisk utenlandslevering gjenstår:** mottakeren må være registrert og støtte
Peppol BIS Billing 3.0 for begge dokumenttyper. Lokale profiler som XRechnung
og PINT er ikke automatisk kvalifisert eller konvertert av denne endringen.
En teknisk vellykket XML-/mockprøve er ikke bevis på mottakerens import, betaling
eller regnskapsmessige aksept. Prøv med avtalt utenlandsk mottaker og kontroller
nummer, PDF, betalingsopplysninger, kreditreferanse, status og kvittering.

[Peppols valgfrie postnummer](https://docs.peppol.eu/poacc/billing/3.0/syntax/ubl-invoice/cac-AccountingCustomerParty/cac-Party/cac-PostalAddress/cbc-PostalZone/),
[offisielle utgivelsesnotater](https://docs.peppol.eu/poacc/billing/3.0/release-notes/),
[Recommands rå XML-transport](https://docs.recommand.eu/reference/sending/send-document).
