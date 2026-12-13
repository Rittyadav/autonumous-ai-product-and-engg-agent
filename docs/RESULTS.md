# Decision evaluation

Mode — offline

Median create time 1.38 ms. P95 2.04 ms. Reported model tokens 0. Fallbacks 0.

This is a small, hand-labeled development set in English. Scores include rules and retrieval. They do not estimate production accuracy. Latency includes SQLite and varies by host. No live customer data is used.

## Intent · 22/24 (91.7%)

| Input | Expected | Actual | Result |
|---|---|---|---|
| Orders vanish when I reload the browser | Bug | Bug | Pass |
| The invoice PDF is blank on iPad | Bug | Bug | Pass |
| Page hangs at checkout | Bug | Bug | Pass |
| Login keeps crashing | Bug | Bug | Pass |
| A receipt prints twice per transaction | Bug | Unclear | Miss |
| Payouts return a 500 for stores in Pune | Bug | Bug | Pass |
| The timezone is configured incorrectly | Operations | Operations | Pass |
| Please grant access to the finance team | Operations | Operations | Pass |
| The billing account is locked | Operations | Operations | Pass |
| The weekly reconciliation job needs a permission change | Operations | Operations | Pass |
| Turn on dark mode for my account | Operations | Operations | Pass |
| Our field reps want offline sync | Feature | Feature | Pass |
| We need PDF downloads | Feature | Feature | Pass |
| Can we add translations for Spanish? | Feature | Feature | Pass |
| Let couriers scan a barcode on arrival | Feature | Unclear | Miss |
| Introduce monthly snapshots for auditors | Feature | Feature | Pass |
| Simplify the current onboarding flow | Enhancement | Enhancement | Pass |
| Improve the existing reporting page | Enhancement | Enhancement | Pass |
| Extend our calendar to support half days | Enhancement | Enhancement | Pass |
| Make results load faster | Enhancement | Enhancement | Pass |
| Add an optional column to our current CSV | Enhancement | Enhancement | Pass |
| I need help | Unclear | Unclear | Pass |
| Hello | Unclear | Unclear | Pass |
| Refunds | Unclear | Unclear | Pass |

## Next missing fact · 6/6 (100.0%)

| Input | Expected | Actual | Result |
|---|---|---|---|
| Dialer is very slow | expected | expected | Pass |
| WhatsApp messages are not reaching customers | context | context | Pass |
| We need a tool for agents to improve productivity | problem | problem | Pass |
| Build scheduled exports. Managers spend 40 minutes preparing each report. | outcome | outcome | Pass |
| The billing dashboard shows incorrect numbers after I refresh. All users are affected. | expected | expected | Pass |
| I want a refund processing tool. Users spend two hours every morning. Reduce it to 15 minutes. | scope | scope | Pass |
