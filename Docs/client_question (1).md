# HarvestIQ: questions for Braj Oil (BRD, monthly files, report formats)

To: Ms. Pooja Garg, Director, Purchase. From: HarvestIQ project team.
Sent on: ____
Last updated: 28 December 2026

**Status:** Answered = the client decided. Open = not decided by the client; our assumption is in `decision_log.md` (number in brackets). **[Loading]** = needed before loading. Counts in the questions are from the first check.

## BRD

| No. | Question | Status |
|---|---|---|
| 1 | **[Loading]** (Devi Singh) Where OIL_PCT is "nt" or blank, what oil content should we use? | Answered: use 42% and flag (D01) |
| 2 | (Devi Singh) Were mandi purchases tested in the mill lab? | Answered: tested on arrival at the mill; results are in the same files (D02) |
| 3 | (Suresh Garg) Should oil and cake sales be shown at all? | Answered: context only (D03) |
| 4 | Rule 3: how are part per cents counted, and is the 2% compounded? Please give a worked example. | Open: client asked for the simplest reading and an example (D04) |
| 5 | Rule 4: does moisture change the price per quintal or only payable weight? Is QTY before or after deduction? | Open: client asked to be told our choice (D05) |
| 6 | Which Bharatpur price, day and variety should a purchase be compared with? Does this include Nadbai purchases? | Open (D06) |
| 7 | For MSP weeks, are Bharatpur district centre dates the right definition? | Open (D07) |
| 8 | What phone and connection will the MD use? Is our dashboard target acceptable? | Open (D08) |

## Monthly files

| No. | Question | Status |
|---|---|---|
| 1 | **[Loading]** Does RATE include the oil premium or deduction? If not, where is it recorded? | Open, high risk (D09) |
| 2 | **[Loading]** 156 rows have AMOUNT different from quantity x rate. Which figure is correct? | Open (D10) |
| 3 | **[Loading]** 43 exact duplicates, and 7 repeated TXN_NO with a quantity-1 copy. Which rows should stay? | Open (D11, D12) |
| 4 | **[Loading]** Should rows with "test" in the party name (3) be set aside? Are test rows marked another way? | Open (D12) |
| 5 | **[Loading]** Is "Tara" the same as Taramira? Are Sarson, SARSO, Mustard and Rai one seed? | Open (D13) |
| 6 | **[Loading]** GRADE often disagrees with OIL_PCT. Which is right? | Open (D14) |
| 7 | **[Loading]** MARKET is blank on 1,037 purchase rows. Gate or mandi? Are "Direct", "Own plant" and "Bharatpur" only for sales? | Open (D15) |
| 8 | How should farmers with a blank or inconsistent PARTY_CODE be identified? | Open (D16) |
| 9 | What do an early or blank PAY_DATE mean? | Open (D17) |
| 10 | What do the remarks "MSP centre band", "nami", "kachra" and "tested" mean for price or weight? | Open (D18) |
| 11 | MOISTURE is blank on 657 purchase rows. Should we assume no deduction? | Open (D05) |

## Report formats

| No. | Question | Status |
|---|---|---|
| 1 | Could you send the purchase register format? | Open (D19) |
| 2 | (Devi Singh) Does the lab "Slip" number match TXN_NO? | Open (D19) |
| 3 | (Devi Singh) Is "Premium/Ded." in rupees or per cent? | Open (D09, D19) |
| 4 | (Rakesh Sharma) Should either register be reproduced, or are they reference only? | Open (D19) |
