# Manuell test: faktura, delkreditnota, betaling og bankavstemming

Bruk et eksisterende testoppsett og en testkunde. Denne varianten forutsetter
Norway/NOK og testregistrering for MVA som er gyldig på bilagsdatoen. Den skal
ikke brukes som virkelig MVA-fakturering for et uregistrert foretak.
Velg **Standard** som leveringsmåte; testen trenger ingen EHF-sending eller
virkelig pengeoverføring. Testregistreringer skal ikke legges i ordinær drift.

Bruk ERPNexts ordinære dokumenter og automatisk tildelte numre. Ikke kanseller
originalfakturaen når du skal lage kreditnota; bruk returfunksjonen.

## 1. Faktura: 2 500 kroner

Åpne **Salgsfaktura** og bruk en egnet ubrukt kladd eller opprett en ny.
Velg testkunde, foretak, dagens dato og NOK. Bruk en eksisterende salgsartikkel
som ikke lagerføres, antall **2**, enhetspris **1 000 kroner ekskl. MVA**,
ingen rabatt og ingen lageroppdatering. Merk beskrivelsen «TEST – simulert
regnskapsflyt». Velg avgiftskategori **Norge MVA 25 %** og kontroller at den
eksisterende utgående malen hentes. Forfallsdato skal være 14 dager etter
fakturadato når den avtalte standarden er valgt.

Kontroller **2 000 netto + 500 MVA = 2 500 totalt**. Lagre og velg **Send inn**.
Noter fakturanummeret og kontroller **Utestående beløp = 2 500** samt vedlagt PDF.
Avklar avvik før neste trinn.

## 2. Delkreditnota: −1 250 kroner

Fra originalfakturaen velger du **Opprett → Retur / kreditnota**
(`Return / Credit Note`). Behold originalnummeret i **Retur mot**.
Endre antall til **−1**, behold positiv enhetspris **1 000** og opprinnelige
avgiftsvalg. Resultatet skal være **−1 000 netto − 250 MVA = −1 250 totalt**.

Fjern avkrysningen **Oppdater eget utestående beløp** (`Update Outstanding for Self`)
før du lagrer og sender inn. I denne native flyten reduserer kreditnotaen da
originalens utestående. Noter kreditnotanummeret og kontroller originalreferanse
og PDF. Last originalfakturaen på nytt: **utestående skal være 1 250**.
Hvis den fortsatt viser 2 500, avklar kreditnotaens innstilling før betaling.
Denne delkrediteringen skal ikke ha en separat refusjonsbetaling.

## 3. Innbetaling: 1 250 kroner

Fra originalfakturaen velger du **Opprett → Betaling**. Kontroller:

- Betalingstype **Innbetaling** (`Receive`) og riktig kunde.
- Kundekonto **1500** og bankhovedbok **1920**, med riktig firmabankkonto.
- Beløp **1 250 NOK** og originalfaktura med **Tildelt beløp = 1 250**.
- **Ikke tildelt beløp = 0**, ingen betalingsdifferanse og ingen avskrivning.
- Dagens testdato og en entydig referanse, eksempelvis `TEST-BANK-` med fakturanummeret.

Lagre og send inn. Noter betalingsbilagets nummer. Last fakturaen på nytt og
kontroller **Utestående beløp = 0**.

## 4. Simulert kontoutskriftslinje

Finn **Banktransaksjon** i søket og opprett en ny med samme firmabankkonto,
dato, NOK og referanse. Bruk **Innbetaling = 1 250**, **Utbetaling = 0** og
beskrivelse «TEST – simulert innbetaling». Velg kunde dersom feltene vises.
Lagre og send inn. Noter banktransaksjonsnummeret; før matching skal
**Ikke tildelt beløp = 1 250**.

Banktransaksjonen representerer bankens kontoutskriftslinje. Den er ikke en
ny betalingsregistrering. Ved virkelig bankflyt bruker du den faktisk importerte
banklinjen i stedet for å registrere en ekstra manuell linje.

## 5. Bankavstemming

Åpne **Bankavstemming** (`Bank Reconciliation Tool`). Velg foretak,
samme firmabankkonto og et datointervall som inkluderer testdatoen.
Velg **Hent uavstemte poster**. På den noterte banktransaksjonen åpner du
**Handlinger** og **Match Against Voucher**, altså matching mot et eksisterende
bilag. Marker betalingsbilaget fra trinn 3 med riktig nummer, referanse og
**1 250 kroner**, og bekreft matchingen.

Bruk det eksisterende betalingsbilaget. **Create Voucher** oppretter et nytt
bilag og passer ikke i denne testen, siden betalingen allerede er bokført.

## 6. Resultat

| Kontroll fra akkurat denne testen | Forventet |
| --- | ---: |
| Faktura inkl. MVA | 2 500 |
| Kreditnota inkl. MVA | −1 250 |
| Innbetaling | 1 250 |
| Originalfakturaens utestående | 0 |
| Banktransaksjonens tildelte beløp | 1 250 |
| Banktransaksjonens ikke tildelte beløp | 0 |
| Endring på bankhovedbok 1920 | +1 250 |
| Netto salgsinntekt | 1 000 |
| Netto utgående MVA | 250 |

Banktransaksjonen skal være **Avstemt**, koblet til riktig betalingsbilag,
og betalingens avstemmingsdato skal stemme med banktransaksjonens dato.
Matchingen skal ikke bokføre bankbeløpet en gang til. Samlede kontosaldoer og
samlet avstemmingsdifferanse kan også inneholde tidligere testposter.

For å følge opp prøven trengs bare dokumentnumrene for faktura, kreditnota,
betaling og banktransaksjon, fakturaens utestående samt banktransaksjonens
status og ikke tildelte beløp. Ikke del bankkontonummer eller kontoutskrift.

Native kilder i låst ERPNext: Sales Invoice/make_sales_return, Payment Entry/
get_payment_entry, Bank Transaction og Bank Reconciliation Tool. Automatiske
prøver av den samme typen flyt finnes i tests/runtime-core-accounting.py og
tests/runtime-vat.py. Denne manuelle serverprøven er et separat akseptpunkt.
