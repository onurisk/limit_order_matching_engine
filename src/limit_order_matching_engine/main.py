from enum import Enum
from enum import auto
from decimal import Decimal, InvalidOperation
import sys
from collections import deque
from sortedcontainers import SortedDict


class Action(Enum):
    BUY = auto()
    SELL = auto()


bids: SortedDict[Decimal, deque[int]] = SortedDict()
asks: SortedDict[Decimal, deque[int]] = SortedDict()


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
    if type(price) is not Decimal or not price.is_finite() or price <= 0:
        raise ValueError("Invalid price.")
    if type(amount) is not int or amount <= 0:
        raise ValueError("Invalid amount.")
    if not isinstance(action, Action):
        raise ValueError("Invalid action.")

    current_book, opposite_book, best_level_index = (bids, asks, 0) if action is Action.BUY else (asks, bids, -1)

    while opposite_book and amount > 0:
        resting_price, resting_quantities = opposite_book.peekitem(best_level_index)

        if action is Action.BUY:
            if price < resting_price: break
        elif action is Action.SELL:
            if price > resting_price: break

        while resting_quantities and amount > 0:
            fill_quantity = min(resting_quantities[0], amount)
            resting_quantities[0] -= fill_quantity
            amount -= fill_quantity
            if resting_quantities[0] == 0: resting_quantities.popleft()
            report_order(action, resting_price, fill_quantity)

        if not resting_quantities: del opposite_book[resting_price]

    if amount > 0:
        if price in current_book:
            current_book[price].append(amount)
        else:
            current_book[price] = deque([amount])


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