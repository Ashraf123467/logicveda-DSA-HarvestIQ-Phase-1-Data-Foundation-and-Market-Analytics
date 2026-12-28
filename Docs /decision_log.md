### Decision #5: Oil & Cake Sales Rows (`Tel bikri`, `Khal bikri`, `Sale`)
- **Date:** 2026-12-28
- **Decided by:** Pooja Garg (Director, Purchase)
- **Status:** Resolved
- **Context:** Open Point #3 from BRD v1.0 (`LV/DEL/BRD/2026-255`) regarding whether non-procurement sales rows (`Tel bikri`, `Khal bikri`, `Sale`) should be excluded or retained.
- **Decision:** Treat these rows as **context only**. Keep them out of all procurement tables (`fct_purchases`, etc.) and store/display them in a **separate context table** (e.g., `ctx_sales_reference`).
- **Impact:** Prevents overstating procurement volumes/spend while preserving sales context if needed for reference.
