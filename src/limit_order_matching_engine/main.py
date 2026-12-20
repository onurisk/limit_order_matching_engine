from decimal import Decimal, InvalidOperation
import sys
from .action import Action
from . import matching_engine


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
            for k, v in book.items():
                print(f"  {list(v)} @ {k}")


def print_intro(width: int):
    print("=" * width)
    print("LIMIT ORDER MATCHING ENGINE".center(width))
    print("=" * width)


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

            print(f"\n[ORDER] {action.name.upper()} {amount} @ {price}\n")
            filled = orderbook.place_limit_order(action, price, amount)
            if filled:
                report_filled_orders(action, filled)
                print()
            asks, bids = orderbook.get_order_book()
            print_orderbook(asks, bids)
            print()
            print("-" * width)

        except (ValueError, InvalidOperation) as exc:
            print(exc)
                
        except (EOFError, KeyboardInterrupt):
            print("Exiting...")
            break


def main():
    run_cli()


if __name__ == "__main__":
    main()