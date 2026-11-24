# Limit Order Matching Engine

Welcome to the Limit Order Matching Engine! This is a Python command-line program that matches buy and sell limit orders using price-time priority. Any unfilled quantity stays in the order book at the order’s limit price.

## How to Run

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then clone the repository and run:

```bash
git clone https://github.com/onurisk/limit_order_matching_engine.git
cd limit_order_matching_engine
uv run limit-order-matching-engine
```

On the first run, uv sets up the Python environment and installs the project and its dependencies.

## Quick Example

Enter `sell`, `100`, and `5` at the prompts. Then enter `buy`, `100`, and `2`. The engine prints `Filled 2 @ 100` and leaves 3 units for sale at `100`. Type `exit` to quit.

### Run the demo from a file

From the repository root, run the orders in [demo.txt](demo.txt).

**Bash or zsh**

```bash
uv run limit-order-matching-engine < demo.txt
```

**PowerShell**

```powershell
Get-Content .\demo.txt | uv run limit-order-matching-engine
```

## Tests

Run the test suite from the repository root:

```bash
uv run python -m pytest -v
```