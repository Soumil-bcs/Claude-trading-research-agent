# Research process (high level)

This page describes *how* ideas are evaluated, not *which* ideas are used. Specific strategies, signals, parameters and results are deliberately left out.

## The pipeline

```mermaid
flowchart LR
    A[Idea<br/>from papers, data, my own<br/>or online claims] --> B[Pre-register<br/>hypothesis + test plan]
    B --> C[Backtest<br/>in-sample]
    C --> D{Out-of-sample<br/>after costs?}
    D -- no --> X[(Rejected-ideas log)]
    D -- yes --> E[Paper trade<br/>forward]
    E --> F{Fixed promotion rule}
    F -- no --> X
    F -- yes --> G[Live, small size]
    G --> H[Rolling review<br/>vs benchmark]
    H -- breaks down --> X
    X -. re-test when data, costs<br/>or regime change .-> B
```

## Rules the research agent follows

- **Write it down first.** The hypothesis, the test, and what counts as a pass are recorded before looking at results.
- **Out of sample or it didn't happen.** Fit on one period, judge on a later one the idea has never seen. Recent years get more weight, older history is used to understand how ideas fail.
- **Costs are part of the test.** Commissions, regulatory fees, spreads and realistic fills are included. Many ideas that look good before costs don't survive them.
- **Few knobs.** Ideas with many tunable parameters are treated with suspicion. A result must hold up when parameters, periods and tickers are nudged.
- **Count every try.** A running count of ideas tested is kept, because with enough tries some will look significant by luck. The bar rises with the count.
- **No survivorship bias.** Stock-level tests use the historical index membership as it was at each date, including companies that later dropped out.
- **Judge slowly.** Live results are judged over a rolling multi-month window against a benchmark, never on one week, and rules aren't tweaked in response to short-term noise.
- **Log failures.** Every rejected idea goes in a log with the reason, so it isn't re-tested by accident, and so it can be re-tested deliberately if the data or costs change.
- **Public, legal data only.** No paywall bypassing, no private groups, no non-public information. When a data source is blocked, the agent hunts for a legitimate free alternative instead of a workaround.

## Testing online claims

When I see a trading claim online (a video, a post), the agent transcribes it, turns it into a testable rule, and runs it through the same pipeline. Most don't survive out-of-sample testing after costs, and that result is logged too.

## Tooling

- Python scripts for data pulls (with caching, rate-limit spacing and retries), backtests and logs.
- Free sources such as exchange and regulator publications, public market data APIs and academic factor libraries.
- A daily self-check script that verifies the pipeline end to end.
