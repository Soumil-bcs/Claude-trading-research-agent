# Why Webull (OpenAPI)

The execution side needs a broker with a programmatic API that a small retail account in Singapore can actually use. Webull's OpenAPI fit that best when the project started. This page is my honest view, based on building on it, not an endorsement.

## Pros

- **Retail API access.** An official REST/SDK API available to individual accounts, without running a desktop gateway application all day.
- **Low cost at small size.** Commission-free US stock trades at the time of writing (regulatory fees still apply), which matters a lot when positions are small and a fixed fee per order would eat the edge.
- **Fractional shares.** Lets a small account hold a diversified set of positions instead of a few whole shares.
- **Options access** through the same API (single-leg orders; options carry a per-contract fee).
- **Read-only data connector.** A separate read-only connector lets the research agent check quotes, positions and balances without any ability to trade, which fits the separation-of-powers design.
- **Decent rate limits** for order placement at this scale.

## Cons and limits I hit

- **Fewer order types than the app.** Through the API in my region, several types were refused or unavailable: bracket / one-triggers-other orders, trailing stops, multi-leg option strategies such as verticals, and selling options to open. The working pattern is a plain entry followed by a separate stop order, and the bot emulates the rest itself.
- **Order preview is not proof.** The preview endpoint accepted orders that were then refused at placement, and it does not check holdings or whether the market session is open. Only a real order settles whether something works.
- **Sparse error codes.** Some refusals come back with generic or undocumented codes (for example a "system busy" error for an order type that is simply unsupported), so the cause of a refusal can be hard to pin down.
- **Fractional-share restrictions.** Fractional orders only accept market or marketable limit orders, and stops can't sit on fractional positions, so risk exits on fractional positions have to be handled by the bot. A limit priced from a stale quote can be refused, so the bot fetches a fresh quote right before each order. A sell order can also be refused if it is sent before a newly filled fractional position appears in the account.
- **No sandbox** for my region, so order behaviour had to be tested with tiny live orders.
- **Strict throttling.** Exceeding rate limits on account endpoints can lead to a temporary IP block, so polling needs care.
- **Limited intraday history** from the API, so research uses other free sources for longer history.
- **Docs change.** Regional docs are updated without much notice; a small script diffs them weekly.
- **Token housekeeping.** API tokens expire after a period of inactivity. While the service keeps running, the SDK renews the token itself; a two-factor approval in the app is needed only for the first login on a new machine or after a long gap.

## Alternatives considered

| Broker | Why it's attractive | Why not (for now) |
|---|---|---|
| Interactive Brokers | Broadest API and order types, global markets, strong for scaling up | Gateway/TWS process to keep running, more complex setup, fees matter more at very small size |
| moomoo / Futu, Tiger | Popular in Singapore, have APIs | Also rely on a local gateway process; I preferred Webull's setup for this project |
| Alpaca | Very developer-friendly API, paper trading sandbox | Account availability and features for my region were a poor fit at the time |

The plan is to keep the execution layer broker-agnostic where practical (the message contract doesn't mention the broker), so switching later, for example to Interactive Brokers when the account grows, mostly means rewriting the bot's order adapter.
