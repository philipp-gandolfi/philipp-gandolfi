# Philipp Gandolfi

**Freight document checks: find the charge that does not follow from the facts, before it is paid.**

More than ten years in international freight forwarding: ocean and air freight, customs, pricing and key accounts. I write down the rules a freight document has to meet and test them in open code. Basel, Switzerland · open to relocation to the US.

### Start here: demurrage and detention invoices

A D&D invoice is right only if its charge days follow from the container's events and the agreed free time. [free-time-clock](https://github.com/philipp-gandolfi/free-time-clock) checks the dates and information behind each invoice line, replays the free-time policy from the event dates and names the rule behind every finding. Apache 2.0, standard-library Python, synthetic data.

- **Try it, no install:** the [free-time calculator](https://philipp-gandolfi.github.io/free-time-clock/) in your browser, or three commands in a [codespace](https://codespaces.new/philipp-gandolfi/free-time-clock?quickstart=1).
- **Pilot with your data:** one lane and one month of D&D invoices with their container events. You get a line-by-line check report and a call about what it shows. Write to [philipp.gandolfi@gmail.com](mailto:philipp.gandolfi@gmail.com).
- **For forwarders:** check the D&D invoices you receive before you pay them, and the ones you bill onward as an NVOCC before they go out. For onward invoices, the 30-day clock starts when the upstream invoice is issued. An [independent mapping proposal](https://github.com/philipp-gandolfi/free-time-clock/tree/main/examples/cw1kit-mapping) shows, on synthetic data, how a CargoWise milestone export would feed the check. It is not an official integration.

The same method checks invoice payment dates ([invoice-clock](https://github.com/philipp-gandolfi/invoice-clock)) and freight order handoffs ([Freight Order Demo](https://github.com/philipp-gandolfi/freight-order-demo)).

Also open to roles in logistics program management and AI operations · [LinkedIn](https://www.linkedin.com/in/grinderxxi)

## Featured: [Control Before Scale](https://github.com/philipp-gandolfi/control-before-scale)

A 93-page board paper on how a board sets goals, decision rights and the terms for scaling an AI pilot, published with the kit behind it: nine modules, about 42,500 lines of code and 2,951 automated test ids in 14 suites.

- **The rule.** Every business object gets a home: one place where its facts count, one person who answers for it, one defined way to change it.
- **The ask.** One ocean import lane, 120 days, and a rule signed before launch that decides whether the pilot continues.
- **The honest limit.** Everything is tested on model data. Nothing has run in a live company environment yet, and the paper says so.
- **Try it.** The [Freight Order Demo](https://github.com/philipp-gandolfi/freight-order-demo) runs two of the modules on one model order in five minutes.

## Also featured: [make-it-fast](https://github.com/philipp-gandolfi/make-it-fast)

*Make it work. Make it right. Make it fast.* The same discipline as Control Before Scale, applied to software performance: measure the baseline, remodel the bottleneck, prove the gain.

- **First module.** One fsync per order becomes group commit: 21.6× more durable orders per second on the same machine, with the same durability promise.
- **Second module.** Row-by-row stock reservations in PostgreSQL become one batched call: 3.9× more orders per second and 86% less CPU per order, with the same reservation contract, verified against the database after every run.
- **Try it.** One command runs a module's designs side by side, in a codespace or on your own machine.

## Projects

**Freight operations**

- [Freight Order Demo](https://github.com/philipp-gandolfi/freight-order-demo) · `alpha` · Shows how one order reference carries from quote to order to handoff, and how a missing customs release stops the handoff.
- [cw1kit](https://github.com/philipp-gandolfi/cw1kit) · `alpha` · Checks a freight system's event export against an open contract and says, line by line, which rule was broken.
- [CargoVault KPI Reconciliation](https://github.com/philipp-gandolfi/cargovault-kpi-reconciliation) · `alpha` · Recomputes a forwarder's twelve monthly CEO figures twice and traces every figure that differs from the released report to the input line behind it.
- [Carrier Exception Demo](https://github.com/philipp-gandolfi/carrier-exception-demo) · `alpha` · Shows, for three everyday air-freight exceptions, the channel, the owner, the missing document and the next step.
- [free-time-clock](https://github.com/philipp-gandolfi/free-time-clock) · `alpha` · Checks demurrage and detention invoice records line by line, names the rule behind each finding and replays a supplied free-time policy from event dates. Try the [policy calculator](https://philipp-gandolfi.github.io/free-time-clock/).

**Invoice and payment controls**

- [invoice-clock](https://github.com/philipp-gandolfi/invoice-clock) · `alpha` · Applies the same field definitions and validation to invoice dates: checks the dates behind a payment export line by line, labels each stretch from invoice to payment and prices every day of waiting. Try it on a synthetic payment export, or compare an early-payment fee in the [browser calculator](https://philipp-gandolfi.github.io/invoice-clock/).
- [What waiting costs Chicago](https://github.com/philipp-gandolfi/invoice-clock/tree/main/case-studies/chicago-2026) · `case study` · In August 2026, the City's inspector general found that its records could not show whether it met its goal of paying contractors within 30 days of receiving a complete and accurate invoice. What an open data contract for invoice dates would measure, with every fact held to its source.
- [Who waits in Los Angeles](https://github.com/philipp-gandolfi/invoice-clock/tree/main/case-studies/los-angeles-2026) · `case study` · A source-checked account of invoice dates, provider advances and monthly contract aging in Los Angeles, with an open data contract and a clearly labeled synthetic demonstration.
- [The 31st day](https://github.com/philipp-gandolfi/invoice-clock/tree/main/case-studies/houston-2026) · `case study` · Reads the Texas prompt-payment clock for Houston and Harris County: the statutory overdue day and interest per invoice, separate stretches before and after the hand-off, and the waits a published payment calendar sets by itself.

**Verification & governance**

- [Claims Ledger Check](https://github.com/philipp-gandolfi/claims-ledger-check) · `alpha` · A GitHub Action that checks claim references, source entries and prohibited wording in reports.

**Public-sector data quality**

- [tax-bill-clock](https://github.com/philipp-gandolfi/tax-bill-clock) · `alpha` · Checks the public dates behind Cook County's property tax bills line by line, from the assessment notice to the second bill, for all 38 townships since 2018. Every date names its source and says whether it was scheduled or documented. Browse the [timeline](https://philipp-gandolfi.github.io/tax-bill-clock/).
- [Every tax bill has a clock](https://github.com/philipp-gandolfi/tax-bill-clock/tree/main/case-study) · `case study` · For tax year 2025, 88 days passed between the Board of Review's last township transmittal and the mailing of the second bill. What the public calendars show for each year, with every fact held to its source.
- [permit-clock](https://github.com/philipp-gandolfi/permit-clock) · `alpha` · Checks San Francisco's public permit dates line by line and labels each monthly interval with its endpoints, day basis and exclusions. Includes an open data contract, reproducible reports and the case study [Two days, two clocks](https://github.com/philipp-gandolfi/permit-clock/tree/main/case-studies/san-francisco-2026). Browse the [monthly tables](https://philipp-gandolfi.github.io/permit-clock/).
- [Same fire, four clocks](https://github.com/philipp-gandolfi/permit-clock/tree/main/case-studies/la-fire-rebuild-2025) · `case study` · Sets the published rebuild permit figures of Los Angeles County, the City of Los Angeles, Malibu, Pasadena and the state side by side, with what each states about itself, and offers shared definitions.
- [Basel traffic counts: daylight-saving review](https://github.com/philipp-gandolfi/philipp-gandolfi/tree/main/case-studies/basel-traffic-counts-dst) · `review` · Ran Open Data Basel-Stadt's own processing step against an open pull request before merge: the change fixes the autumn hour but would create negative intervals and rename the yearly files. Proposed a small fix with a nine-case regression test; awaiting the team's response.

<details>
<summary><b>Same method, other domains</b></summary>

- [Ahead Layer Compiler](https://github.com/philipp-gandolfi/ahead-layer-compiler) · `prototype` · Compiles a coaching staff's own game-plan restrictions onto every page that holds the same call; unknown stays unknown, contradictions are withheld.
- [Engineering Verification Lab](https://github.com/philipp-gandolfi/engineering-verification-lab) · `alpha` · A beam solver checked against closed-form references on three grids, with two deliberate faults the checks must catch.
- [Expected Goals Calibration Lab](https://github.com/philipp-gandolfi/expected-goals-calibration-lab) · `alpha` · A simple xG model trained on earlier matches and checked for calibration on later ones, on public Wyscout data.

</details>

In progress: AI Release Review Benchmark · Hofrechner Schweiz

## How I work

My role is to translate operational requirements into process specifications, decision rules and acceptance criteria. I use AI coding assistants (Claude, ChatGPT, Grok) to implement reference modules and cross-model reviews to challenge their output. Acceptance is based on defined tests. External validation and production readiness remain separate steps.

## Tools

| | |
|---|---|
| **Operations** | Ocean and air freight, customs, agent coordination, rate negotiation, process mapping |
| **Systems** | SAP and CargoWise One (ERP), Microsoft 365 and Graph, Excel and Power Query, Access/VBA |
| **Finance operations** | Accounts payable timelines, early-payment pricing, prompt-payment metrics |
| **Engineering practice** | Python and TypeScript (AI-assisted), pytest, Hypothesis, mutation testing, Gherkin acceptance tests |

## Contact

[philipp.gandolfi@gmail.com](mailto:philipp.gandolfi@gmail.com) · [LinkedIn](https://www.linkedin.com/in/grinderxxi)
