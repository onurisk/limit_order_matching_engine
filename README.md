# Limit Order Matching Engine

Welcome to the Limit Order Matching Engine! This Python engine matches buy and sell orders by price and arrival time.

A **limit order** specifies a quantity and a price per unit. That price is the most a buyer will pay or the least a seller will accept.

The **order book** holds waiting buy orders (**bids**) and sell orders (**asks**). Each trade produces a **fill** recording the price and quantity exchanged.

## One order, three fills

The [demo](demo.txt) starts with three sell orders. The console groups them by price.

```text
Asks
  [3, 4] @ 100
  [5] @ 101
Bids
  None
```

`[3, 4] @ 100` represents two sell orders at the same price. The order for 3 units arrived before the order for 4. A buyer then requests 9 units at a limit of 102.

```text
[ORDER] BUY 9 @ 102

[FILL] Bought 3 @ 100
[FILL] Bought 4 @ 100
[FILL] Bought 2 @ 101

Asks
  [3] @ 101
Bids
  None
```

The engine follows **price-time priority**. It fills the two lowest asks at 100 in arrival order, then takes 2 units at 101. Each trade uses the price of the waiting sell order, so the buyer pays less than the limit of 102. The remaining 3 units stay for sale at 101.

## Run locally

Install [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/getting-started/installation/), then clone the repository and start the command-line interface (CLI).

```bash
git clone https://github.com/onurisk/limit_order_matching_engine.git
cd limit_order_matching_engine
uv run limit-order-matching-engine
```

The project targets Python 3.14. On the first run, `uv` creates the environment and installs the dependencies.

Each session starts with an empty book. Enter `buy` or `sell`, a positive finite price, and a positive whole-number quantity at the prompts. Type `exit` at any prompt to quit.

### Replay the demo

Each order in `demo.txt` uses three lines for the action, price and quantity. Run the command for your shell from the repository root.

**PowerShell**

```powershell
Get-Content .\demo.txt | uv run limit-order-matching-engine
```

**Bash or zsh**

```bash
uv run limit-order-matching-engine < demo.txt
```

## Implementation

The [CLI](src/limit_order_matching_engine/main.py) reads input and displays results. The [`OrderBook` class](src/limit_order_matching_engine/matching_engine.py) validates each order before changing the book. For a valid order, the engine repeats two steps.

1. **Find the best price.** The engine stores buy orders (bids) and sell orders (asks) in separate sorted dictionaries (`SortedDict`), each keyed by price. A buy starts at the lowest ask and a sell starts at the highest bid. If the best price is outside the incoming order’s limit, the engine stops without scanning the remaining prices.
2. **Fill the oldest order at that price.** Each price maps to a double-ended queue (`collections.deque`) of remaining quantities. In the demo, the queue at 100 starts as `[3, 4]`. New orders join the back, and fully filled orders leave from the front. Both operations take constant time. A partial fill reduces the quantity at the front without changing the order’s position.

Any unfilled quantity joins the book at the incoming order’s own limit. Prices use `Decimal` to represent values such as `100.10` exactly.

The CLI gets two kinds of information from the engine.

- `place_limit_order()` returns a list of `(price, quantity)` fills in execution order, or an empty list if nothing traded.
- `get_order_book()` returns a snapshot of the asks and bids. It copies each queue into a tuple so later trades cannot change an earlier snapshot.

### Scope

All orders in a session refer to the same asset, such as shares in one company. The engine processes orders one at a time and keeps the order book in memory until the session ends.

The current version does not support order cancellation or modification.

## Tests

The [test suite](tests/test_limit_order_matching_engine_main.py) checks order validation, price-time priority, full and partial fills, and order book snapshots. It verifies both the trades the engine reports and the orders that remain on the book.

For example, a buyer requests 6 units at a limit of 101. There are 5 units for sale at 100 and another 5 at 102. The expected result is a fill of 5 at 100, a new bid for 1 at 101, and an unchanged ask at 102.

Run all tests from the repository root with this command.

```bash
uv run python -m pytest -v
```
