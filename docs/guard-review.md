# Gjennomgang av appens sperrer, 0.4.46

Gjennomgangen gjelder den låste ERPNext 16.52.1 / Frappe 16.53.0. Formålet er
å fjerne egne hindringer der standardfunksjonene dekker behovet. Ingen ny
nummermotor, slettelogg, hovedbok, dokumentstatus eller bekreftelsesside innføres.

## Fjernet eller overlatt til kjernen

| Tidligere appregel | Oppførsel fra 0.4.46 |
| --- | --- |
| Foretak, returtype og amendment-referanse låses etter første lagring av fakturakladd | Native feltvalg, kontokoblinger, rettigheter og validering brukes. Eksisterende kladdnummer endres ikke automatisk ved et nytt typevalg. |
| Sales Invoice kan ikke endres gjennom native amendment | Native kansellering og amendment tillates. Document Naming Settings bestemmer automatisk suffiks eller neste ordinære nummer. Innstillingen endres ikke av appen. |
| Brukte tilbuds-, kunde- og leverandørserier fryses | Native administrator kan konfigurere, omdøpe og slette disse reglene. Vanlig regnskapsbruker får ingen nye rettigheter. |
| Tilbud har en egen before_rename-sperre | Native allow_rename og rettigheter gjelder, også når administrator bruker den native force-muligheten. Native lenkeoppdatering beholder vedleggskoblingen. |
| Egen on_trash-avvisning for bokførte dokumenter | Native delete_doc avviser før on_trash. Ekstra avvisning er fjernet; sletting er fortsatt forbudt av kjernen. |
| Filvernet stopper nye referanser til originalens filinnhold | Native save_file uten overwrite gjenbruker identiske bytes eller velger et nytt filnavn. Dette tillates, blant annet ved kopiering av amendment-vedlegg. Beskyttede originalreferanser kan fortsatt ikke endres. |

Fra 0.4.45 følger også sletting av faktura-/kreditnotakladder kjernen, inkludert
rettigheter, lenker og Deleted Document. Se [kladdflyten](draft-lifecycle.md).
Native nummerering kan etterlate hull ved kladdsletting; appen gjenbruker eller
omnummererer ikke dokumentene for å skjule dette.

## Beholdt ved et påvist norsk gap

| Vern | Hvorfor standarden alene ikke dekker det |
| --- | --- |
| Manuell omdøping og import av angitt fakturanummer | Native force-rename og Data Import kan omgå maskinell nummerering. Skatteetatens nummereringsuttalelse krever vern mot enkel overstyring; vanlig allow_rename alene dekker ikke de prøvde veiene. |
| Overstyring av brukte fakturaregler, tellere og konkurrerende regler | Document Naming Rule har native radlås og teller, men ingen slik endringslås. Vernet avgrenses til Sales Invoice, inkludert kreditnota. Å flytte en annen regel til eller fra fakturaomfanget omgår ikke vernet. |
| Sletting av kansellerte regnskapsdokumenter | Kjernens Immutable Ledger-vern brukes når aktivt. Appen dekker av-tilstanden og kansellerte tilbud med bevart dokumentasjon. |
| Frakobling, offentliggjøring og overskriving av originalfiler | protect_attached_files brukes for innsendte dokumenter. Appen dekker kansellerte dokumenter, endring av filidentitet og fysisk overskriving før validering, også når en kladd deler filinnholdet. |
| MVA-registrering, fradrag, opprinnelig retursats og norske koder | Kjernen mangler norsk registreringsvirkning, fradragsvalg og rapportkoder. Returens avgiftskart kan lese en endret mal. Disse kontrollene beskytter dokumentert norsk avgiftsbehandling; beregning og hovedbok er fortsatt native. |
| Import-, kvartals-, oppgjørs- og dokumentasjonskontroll | Norske deklarasjonsgrunnlag, kvartalsplikt før registrering og rapportavstemming finnes ikke i standard norsk ERPNext. Kjernebilag, periodevern og File gjenbrukes. Se MVA-dokumentasjonen for hvert konkret gap. |
| ENK-saldi og årsgrunnlag | Regnskapsmessig Asset-avskrivning erstatter ikke norske skattemessige saldoer og årsvalg. Kontrollene gjelder disse opplysningene og deres kobling til native bilag, uten å blokkere den ordinære bilagsflyten generelt. |
| EHF-format og ukjent sendestatus | Offisielle UBL/CEN/Peppol-regler valideres med eksisterende validator. Ny sending blokkeres ved uavklart tidligere utfall for å unngå duplikat, ikke fordi dette er en særnorsk lovregel. |

De siste kontrollgruppene er gjennomgått mot [gjenbruksoversikten](core-reuse-audit.md)
og de eksisterende native prøvene. Dette er ikke et grunnlag for å fjerne
regnskapskontroller bare fordi de melder en feil. Ordinære ERPNext-kontroller av
tilgang, lenker, saldo, returkvantum, periode og duplikater brukes fortsatt direkte.

## Krav og avgrensninger må skilles

Norske krav foreskriver kontrollerbar maskinell nummerering, ikke et bestemt
F/K-prefiks, seks sifre eller et generelt forbud mot automatisk endringssuffiks.
Det tidligere amendment-forbudet hadde derfor ikke tilstrekkelig begrunnelse.
Native originalreferanse og annullert original beholdes. En allerede utsendt
feilfaktura korrigeres med kreditnota med originalreferanse; muligheten for
amendment gir ingen adgang til å omskrive mottakerens faktura.

Krav om beskyttelse av regnskapsmateriale betyr heller ikke at alle kladder,
alle grunndata eller alle administrative serievalg skal låses. Samtidig er
manuelle fakturanumre og tap av originaldokumentasjon faktiske kontrollgap.

Flere MVA-/ENK-avvisninger er **grenser for kvalifisert støtte**, eksempelvis
bestemte valuta-/verdsettingskombinasjoner, årslister og avskrivningsgrupper.
De er ikke generelle lovforbud mot transaksjonen. De beholdes der appens
behandling ellers ville gi ubekreftet eller feil rapportgrunnlag. Relevant
områdedokumentasjon beskriver omfanget; utvidelse krever en kvalifisert
standardflyt før en slik grense kan fjernes.

## Kilder og prøver

- [Skatteetaten: nummerering av salgsdokumenter](https://www.skatteetaten.no/rettskilder/type/uttalelser/prinsipputtalelser/nummerering-av-salgsdokumenter/).
- [Altinn: faktura og kreditnota](https://info.altinn.no/starte-og-drive/regnskap-og-revisjon/regnskap/faktura-salgsdokumentasjon/).
- [Norsk Regnskapsstiftelse: NBS 1, sikring av regnskapsmateriale](https://www.regnskapsstiftelsen.no/bokforing/bokforingsstandarder/nbs-1-sikring-av-regnskapsmateriale/).
- Låst Frappe: model/naming.py, model/document.py, model/rename_doc.py,
  model/delete_doc.py, Document Naming Rule og File; låst ERPNext:
  AccountsController og dokumentmetadata.
- tests/runtime-app.py prøver reell installasjon, vanlig eier/Desk,
  kladdredigering, begge native amendment-navnevalg, beholdt original,
  administratorens øvrige serier, fakturaserievern og dokument-/filvern.
  Hele appprøven følger hovedbok, MVA, SAF-T og ENK gjennom eksportert restore.

Dette er en konkret gjennomgang og teknisk kvalifisering. Den erstatter ikke
foretakets egen regnskapsmessige aksept eller risikovurdering.
