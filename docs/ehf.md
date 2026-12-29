# EHF – gjeldende oppsett og aksept

ERPNext utsteder faktura og kreditnota, tildeler nummer og fører regnskapet.
**Recommand er valgt transport av den ferdige XML-filen.** SendRegning er ikke
aktiv leverandør. Brukeren har bekreftet sending/mottak av faktura og kreditnota
i playground med samme ERPNext-nummer og den bevarte ERPNext-PDF-en vedlagt.
Brukeren har også bekreftet overført og fungerende produksjonsmottak hos
Recommand. Utgående produksjonslevering og faktisk utenlandsk innlesing er
fortsatt egne akseptpunkter.

## Kjerne og gjenbruk

Den låste EDocument-generatoren brukes som Python-bibliotek. Ingen egen faktura,
nummermotor, reskontro, valutamotor eller EDocument-arbeidsflate opprettes.
Native faktura, retur, avgiftsrader, betalinger, adresser og Bank Account er kilder.
Den norske appen tilpasser identifikatorer, dokumenterte avgiftsvalg,
vedlagt PDF og transport. Original XML og kvitteringer bevares privat.
UBL 2.1, CEN og Peppol BIS Billing valideres med låste offisielle kilder;
gjeldende Peppol-regler er **3.0.22-hotfix**, se `ehf_data/source.json`.

## Oppsett og normal flyt

1. På foretaket: aktiver Recommand, velg riktig miljø og oppgi Recommands
   Company ID (`c_…`), API-nøkkel og hemmelighet. Company ID er ikke Peppol-adressen
   (`0192:…`). Hold tilgangsopplysninger utenfor Git, chat og offentlige logger.
2. Bruk foretakets riktige organisasjonsnummer og native adresse/bankkonto.
   Kunden må ha riktig organisasjonsnummer, fakturaadresse og avtalt mottakerreferanse.
   Kladdens tax_id oppdateres fra kundens gjeldende verdi med native oppslag og
   lagring. Bokførte dokumenter og gamle XML-originaler endres ikke.
3. Velg EHF som leveringsmåte på vanlig salgsfaktura. Bokføring klargjør og
   bevarer XML med akkurat den ERPNext-PDF-en som allerede er produsert for
   dokumentets valgte språk. Ingen oversettelse eller regenerering hos transporten.
4. Send med fakturaens ordinære Recommand-handling og hent leveringsstatus.
   «EHF-fil er klargjort» er ikke levert. Testmiljø merkes uttrykkelig.
   HTTP 422/ukjent utfall skal undersøkes før nytt forsøk; ikke nullstill gamle
   sendeforsøk eller endre original XML for å tvinge gjennom en gjentakelse.
5. Opprett kreditnota gjennom kjernens returfunksjon fra originalfakturaen.
   Kontroller beløp, originalreferanse og mottakerreferanse; bokfør og send i
   samme flyt. Også kreditnota beholder sitt ERPNext-nummer og sin ERPNext-PDF.

## Bank, miljø og åpne leverandørforhold

Den valgte native kundefakturaadressen bestemmer land, ikke språk eller valuta.
Norge får norsk kontonummer først, med IBAN som reserve. Utenlandske kunder
krever IBAN; BIC hentes fra native Bank dersom registrert. Ingen nye bankfelt.

Playground med Peppol Test Network krever en faktisk registrert mottaker.
Recommand har korrigert sin Norge-veiledning: syntetiske norske organisasjonsnumre
kan ikke uten videre registreres i ELMA Test. Bruk et eksisterende foretak som
er tilgjengelig i testnettverket. Et rent simulert playground uten testnettverk
er en annen prøve og dokumenterer ikke Peppol-levering.

Produksjonsmottaket er opplyst flyttet fra tidligere aksesspunkt og fungerer hos
Recommand. Dette er brukerbekreftelse hos transportleverandøren, ikke automatisk
import/bokføring av inngående faktura i ERPNext. Ingen miljø-, nøkkel- eller
MVA-innstillinger endres automatisk som følge av overføringen.
Transportkvittering er heller ikke et løfte om mottakers regnskapsmessige aksept.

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

## Historikk

[Tidligere undersøkelser og delleveranser](ehf-history.md) bevarer kilder og
vurderinger av øvrige leverandører. Bare Recommand er implementert som aktiv
transport; andre leverandører krever konkret bestilling og kvalifisering.
