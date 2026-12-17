# App — UK tax calculator 2026/27 (Sprint 2)

Static, client-side only. Open `index.html` in a browser; nothing typed
into it leaves the page. No backend, no account, no storage.

Four-step journey: gather → questions → review → file (guided only;
per-box filing pack is Sprint 3, and no HMRC box numbers are shown until
verified against the forms).

`app.js` is a browser port of `engine/income_tax.py`: integer pence,
exact rational rates, per-slice half-up rounding. It must never drift
from the engine — `app.test.js` enforces that:

```sh
node app/app.test.js   # from the repo root
```

17 Dec 2026 first run: **10 PASS, 0 FAIL** — every income-kind case
(T01–T05, T07, T10, T11, T13, T14) reproduced to the penny, including
T11 at £9,459.75, which is the pre-filled end-to-end test data in the UI.
The 7 skipped cases are the non-income kinds (CGT matching, pension
charges, T12 not-run), which stay engine-only until their modules land.

Out of scope in the UI, flagged not computed: Scottish rates, student
loans, HICBC, rental/self-employment/foreign income, payments on
account (T12 basis still unverified).
