# HarvestIQ Release 1.0: decision log

Client reply from Ms. Pooja Garg recorded 22 December 2026. Last updated 28 December 2026.
**Confirmed** = the client answered. **Assumed** = our choice, to be revisited if she says otherwise.

## Confirmed by the client

| ID | Decision |
|---|---|
| D01 | Oil content "nt" or blank: use 42% and flag the row. |
| D02 | Mandi lots were tested on arrival at the mill; results are in the same files. |
| D03 | Oil and cake sales are shown for context only, not as a comparison measure. |

## Assumed: calculations (not yet built)

| ID | Question | Assumption |
|---|---|---|
| D04 | Rule 3 rounding | Count full per cents from 42, dropping the fraction: 40.5 is -1, 42.5 is 0. 2% per step, not compounded. Basis price = price paid / (1 + 0.02 x steps). |
| D05 | Rule 4 moisture | Full per cents above 8 reduce payable weight only, not price. QTY is taken as the weight before deduction. Blank moisture: no deduction, flagged. **Client asked to be told this choice.** |
| D06 | Comparison price | Bharatpur mustard modal price, same day; else previous trading day, flagged and counted. Several mustard varieties: simple average. Nadbai purchases also compare with Bharatpur. |
| D07 | MSP weeks | A Monday to Sunday week counts if any Bharatpur district centre was open on any day in it. Source recorded. |
| D08 | Dashboard target | Opens in under 5 seconds on an ordinary laptop; usable at 360 pixels wide. |

## Assumed: monthly files

| ID | Issue | Assumption |
|---|---|---|
| D09 | RATE and premium | RATE is the price actually paid, including any adjustment. No premium is recorded, so R17 lists the expected premium by rule 3 and states that it cannot be checked against a paid figure. |
| D10 | AMOUNT differs from QTY x RATE | Keep QTY and RATE, recompute the amount, flag the row. |
| D11 | 43 exact duplicates | Keep one copy, set aside the rest. **Applied in the load.** |
| D12 | 7 repeated TXN_NO with different quantity (3 marked "test") | Set aside the copy with quantity 1; keep the other. **Applied in the load.** |
| D13 | Variety names | Sarson, SARSO, Mustard, Rai = mustard. Tara, Taramira = taramira, shown apart and not compared with the mustard price. |
| D14 | GRADE disagrees with OIL_PCT | Use OIL_PCT; keep GRADE as recorded but unused. |
| D15 | Blank MARKET on purchases | Label "Unknown": include in paid-against-market, leave out of gate-against-mandi, show the count. |
| D16 | Blank or inconsistent farmer code | Blank becomes "UNKNOWN"; where a code has several names, the code is the identity. |
| D17 | PAY_DATE early or blank | Leave out of days-to-pay and count them. Blank is not treated as unpaid. |
| D18 | Remarks | Kept as text; no effect on price or weight. |

## Assumed: report formats

| ID | Issue | Assumption |
|---|---|---|
| D19 | Purchase register format not received; lab slip link unknown | Registers are reference only and are not reproduced. Lab results are taken from each ledger row. |

## Team decision: loading

| ID | Decision |
|---|---|
| D20 | The raw table holds values as text, as in the files, without conversion. Set-aside rows go to a separate table with a reason. Party name and mobile number are not written to either table. |

## Row accounting

4,468 rows received = 4,418 loaded + 50 set aside (43 duplicates, 7 quantity-1 copies). All twelve months reconcile with zero difference, and raw file checksums match before and after loading.

## Worked example (D04, D05)

Transaction BR10791, 2 February 2026: 5 quintal, rate Rs 5,930, oil 40.5%, moisture 9%.

- Oil: 1 full per cent below 42, so factor = 0.98.
- Price on 42% basis = 5,930 / 0.98 = **Rs 6,051.02 per quintal**.
- Moisture: 1 full per cent above 8, so payable weight = 5 x 0.99 = **4.95 quintal**.

## Main risk

**D09.** In a first check, rates do not rise with oil content. RATE may therefore be a 42% basis rate, with premiums settled outside the file. If so, D04 would distort the paid-against-market result. To be confirmed with the client before findings are reported.


### Decision #6: Change Request — Display of Oil Premiums vs. Deductions
- **Date:** 2026-12-30
- **Requested by:** Suresh Garg (Managing Director)
- **Approved by:** Pooja Garg / Suresh Garg (30 Dec, 6:40 pm)
- **Status:** Resolved
- **Context:** Week 2 change request asking to show only the average premium, not the deductions. Team flagged that hiding deductions would distort net-cost visibility and conflict with BRD Requirement R17 and stakeholder transparency for farmers' leaders.
- **Decision:** Keep **Average Premium** as the headline KPI on the **Executive Overview** tab, while retaining **premiums, deductions, and the net average oil adjustment** in the **Lab Insights and Audit** tab.
- **Impact:** Satisfies MD morning-read preference without obscuring deductions or violating R17 audit compliance.

### Decision #7: Average Oil Content by Village (R18 — Change Request)
- **Date:** 2026-12-31
- **Requested by:** Suresh Garg (MD) via Pooja Garg (Director, Purchase)
- **Approved by:** Pooja Garg (31 Dec, 6:02 pm)
- **Status:** Accepted (pending confirmation reply)
- **Decision:**
  - Include **Average Oil Content by Village** (R18) in Release 1.0 under the Lab Insights tab and Findings Report (`Taramira` kept separate per Rule 6).
  - **Minimum lot count (Assumption):** Default filter set to **3 lots per village** to reduce small-sample bias.
  - **Imputed `"nt"` rows:** Use **42.0%**, flag each row (`oil_imputed_flag = TRUE`), and show the **count of flagged rows next to each village**.
- **Impact:** No change to Must-Have (M) scope or the 21 January 2027 release date.
