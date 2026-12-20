from decimal import Decimal, InvalidOperation
import sys
from .action import Action
from . import matching_engine
from collections.abc import Callable


# CLI Output Design

def report_filled_orders(action: Action, filled: list[tuple[Decimal, int]]):
    past_tense = ""
    if action is Action.BUY:
        past_tense = "Bought"
    elif action is Action.SELL:
        past_tense = "Sold"
    for resting_price, fill_quantity in filled:
        print(f"[FILL] {past_tense} {fill_quantity} @ {resting_price}")


def print_orderbook(
        asks: dict[Decimal, tuple[int, ...]],
        bids: dict[Decimal, tuple[int, ...]],
        ):
    books = [("Asks", asks), ("Bids", bids)]
    for label, book in books:
        print(f"{label}")
        if not book:
            print("  None")
        else:
            for resting_price, resting_quantities in book.items():
                print(f"  {list(resting_quantities)} @ {resting_price}")


def print_intro(width: int):
    print("=" * width)
    print("LIMIT ORDER MATCHING ENGINE".center(width))
    print("=" * width)


# Reading and Handling Inputs

def convert_action(action: str) -> Action:
    try:
        return Action[action.upper()]
    except KeyError as exc:
        # this exception chaining is to avoid read_input from the responsibility of knowing enum conversion
        raise ValueError("Invalid action.") from exc


def read_input[T](prompt: str, converter: Callable[[str], T], input_name: str, retry_on_error: bool) -> T | None:
    while True:
        current_input = input(prompt).strip().lower()
        if current_input == "exit": return None
        try:
            return converter(current_input)
        except (ValueError, InvalidOperation):
            if retry_on_error:
                print(f"Please enter a valid {input_name}.")
            else:
                # raise exception to terminate for .txt inputs (demo mode)
                raise


def run_cli() -> None:
    orderbook = matching_engine.OrderBook()

    width = 40
    print_intro(width)

    input_prompt = ""
    price_prompt = ""
    amount_prompt = ""

    user_present = sys.stdin.isatty()

    if user_present:
        print("\nWelcome to Limit Order Matching Engine!")
        print("Exit whenever by typing 'exit'.")
        input_prompt = "Type 'buy' or 'sell' for desired order type: "
        price_prompt = "Price: "
        amount_prompt = "Amount: "   

    while True:
        try:
            action = read_input(input_prompt, convert_action, "action", user_present)
            if action is None: break

            price = read_input(price_prompt, Decimal, "price", user_present)
            if price is None: break
        
            amount = read_input(amount_prompt, int, "amount", user_present)
            if amount is None: break

            filled = orderbook.place_limit_order(action, price, amount)
            print(f"\n[ORDER] {action.name.upper()} {amount} @ {price}\n")
            if filled:
                report_filled_orders(action, filled)
                print()
            asks, bids = orderbook.get_order_book()
            print_orderbook(asks, bids)
            print()
            print("-" * width)

        except (ValueError, InvalidOperation) as exc:
            print(exc)
            # terminate if the input channel is .txt (demo mode)
            if not user_present: break
                
        except (EOFError, KeyboardInterrupt):
            break

    print("Exiting...")


def main():
    run_cli()


if __name__ == "__main__":
    main()