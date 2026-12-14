from enum import Enum
from enum import auto
from decimal import Decimal, InvalidOperation
from collections import defaultdict
import sys
import pprint

class Action(Enum):
    BUY = auto()
    SELL = auto()

bids: dict[Decimal, list[int]] = defaultdict(list)
asks: dict[Decimal, list[int]] = defaultdict(list)


def report_order(action: Action, price: Decimal, amount: int):
    print(f"{action.name.capitalize()} {amount} @ {price}\n")


def print_orderbook():
    books = [("Asks", asks), ("Bids", bids)]
    for label, book in books:
        print(f"{label}")
        if not book:
            print("  None\n")
        else:
            for k, v in book.items():
                print(f"  {v} @ {k}\n")


def place_limit_order(action: Action, price: Decimal, amount: int) -> None:
    if price.is_infinite() or price <= 0:
        raise ValueError("Invalid price.")
    if amount <= 0:
        raise ValueError("Invalid amount.")

    if action is Action.BUY:
        matching_orders: dict[Decimal, list[int]] = {
            k: v for k, v in asks.items() if k <= price
            }
        matching_orders = dict(sorted(matching_orders.items()))
    elif action is Action.SELL:
        matching_orders: dict[Decimal, list[int]] = {
            k: v for k, v in bids.items() if k >= price
            }
        matching_orders = dict(sorted(matching_orders.items(), reverse=True))

    for decimal_price, decimal_price_orders in matching_orders.items():
        while decimal_price_orders and amount > 0:
            to_fill = min(decimal_price_orders[0], amount)
            decimal_price_orders[0] -= to_fill
            amount -= to_fill
            if decimal_price_orders[0] == 0: decimal_price_orders.pop(0)
            if not decimal_price_orders:
                if action is Action.BUY:
                    del asks[decimal_price]
                else:
                    del bids[decimal_price]
            report_order(action, decimal_price, to_fill)

    if amount > 0:
        if action is Action.BUY:
            bids[price].append(amount)
        elif action is Action.SELL:
            asks[price].append(amount)


def run_cli() -> None:
    input_prompt = ""
    price_prompt = ""
    amount_prompt = ""

    user_present = sys.stdin.isatty()

    if user_present:
        print("Welcome to Limit Order Matching Engine!\n")
        print("Exit whenever by typing 'exit'.")
        input_prompt = "Type 'buy' or 'sell' for desired order type: "
        price_prompt = "Price: "
        amount_prompt = "Amount: "
        

    while True:
        try:
            action_input = input(input_prompt).strip().lower()

            if action_input == "exit": break
            if action_input not in ("buy", "sell"):
                print("Invalid action. Please try again.")
                continue

            price_input = input(price_prompt).strip()
            if price_input == "exit": break
        
            amount_input = input(amount_prompt).strip()
            if amount_input == "exit": break
        
            action = Action.BUY if action_input == "buy" else Action.SELL
            price = Decimal(price_input)
            amount = int(amount_input)
    
            place_limit_order(action, price, amount)
            print_orderbook()

        except (ValueError, InvalidOperation) as exc:
            print(exc)
                
        except (EOFError, KeyboardInterrupt):
            print("Exiting...")
            break


def main():
    run_cli()


if __name__ == "__main__":
    main()