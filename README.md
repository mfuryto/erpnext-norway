# ERPNext Norway

Norsk tilpasning for ERPNext, med vekt på vanlig arbeidsflyt og gjenbruk av standardfunksjoner.

**Status:** Ekstern norsk app med dokumentbevaring, språk, kontoplan, MVA,
SAF-T, ENK-grunnlag for 2026, avgrenset beregningsgrunnlag for 2027 og EHF via
Recommand. Teknisk kvalifisering og
brukerens regnskapsmessige produksjonsaksept er forskjellige milepæler.
Se [gjeldende status og gjenstående aksept](docs/handover.md).

- Vedvarende Docker Compose-oppsett med data under prosjektets private `data/`-mappe.
- Native ERPNext-backup med privat driftskonfigurasjon og prøvd gjenoppretting.
- [Minimal norsk app](docs/norwegian-app.md) med native nummerserier, dokument-/vedleggsvern
  og oppdatering gjennom full backup, native installasjon og migrering.
- [Norsk kontoplan](docs/norwegian-chart.md) som standardmal for nye Norway/NOK-selskaper,
  med kilde/lisens og native kontooppretting. CSV beholdes for eksplisitt valgt overgang.
- ERPNexts standard modulvisning, med tilbakeføring av tidligere modulskjuling.
- Norsk skjermspråk i grunndata, innstillinger og regnskapsflyt, samt norske/engelske
  salgsdokumenter. Se [språkomfang og aksept](docs/language.md).
- [MVA-registrering og senere overgang](docs/vat-registration.md), native satser og
  linjefradrag, rapportgrunnlag og oppgjør. [Samlet MVA-plan](docs/vat-plan.md)
  viser prøvd omfang og åpne gap.
- [ENK: eiertransaksjoner og årsgrunnlag](docs/enk-year-end.md) og [skattesaldo og næringsgrunnlag](docs/enk-tax-basis.md) med eksisterende
  bilag, årsrapporter og periodestenging. Årsgrunnlaget omfatter 2026 og [avgrenset 2027-beregning](docs/enk-2027.md); 2027-postlisten avventes.
- Klargjøring før portbytte og stopp av tidligere installasjon uten sletting.
- [SAF-T](docs/saft.md), [EHF via Recommand](docs/ehf.md) og [samlet regnskapsprøve](docs/accounting-acceptance.md).
- ERPNext-kjernen først; tillegg brukes som referanser, ikke som automatisk produktgrunnlag.

Se [installasjon og overgang](docs/runtime.md), [plan og overlevering](docs/handover.md)
og [kjerneoppsett og norske gap](docs/core-minimum.md), samt
[referanser](references/README.md). Hemmeligheter og driftsdata skal aldri i Git.

Oppdater eksisterende installasjon med `./scripts/update.sh`. Filen henter
gjeldende main, bygger appimaget og bruker den eksisterende backup-/migreringsrutinen.
Se også [manuell test av faktura, kreditnota, betaling og bank](docs/test-invoice-bank.md).

Utvikling skjer på `staging`. `main` er stabil kanal og mottar endringer gjennom PR
etter relevante tester. Norsk regnskapsmessig produksjonsaksept er en egen milepæl.
