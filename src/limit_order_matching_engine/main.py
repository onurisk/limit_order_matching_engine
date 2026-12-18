from decimal import Decimal, InvalidOperation
import sys
from collections import deque
from sortedcontainers import SortedDict
from .action import Action
from . import matching_engine


def report_orders(action: Action, filled: list[tuple[Decimal, int]]):
    for resting_price, fill_quantity in filled:
        print(f"{action.name.capitalize()} {fill_quantity} @ {resting_price}\n")


def print_orderbook(
        asks: SortedDict[Decimal, deque[int]],
        bids: SortedDict[Decimal, deque[int]],
        ):
    books = [("Asks", asks), ("Bids", bids)]
    for label, book in books:
        print(f"{label}")
        if not book:
            print("  None\n")
        else:
            for k, v in book.items():
                print(f"  {v} @ {k}\n")


def run_cli() -> None:
    asks: SortedDict[Decimal, deque[int]] = SortedDict()
    bids: SortedDict[Decimal, deque[int]] = SortedDict()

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
    
            filled = matching_engine.place_limit_order(asks, bids, action, price, amount)
            report_orders(action, filled)
            print_orderbook(asks, bids)

        except (ValueError, InvalidOperation) as exc:
            print(exc)
                
        except (EOFError, KeyboardInterrupt):
            print("Exiting...")
            break


def main():
    run_cli()


if __name__ == "__main__":
    main()