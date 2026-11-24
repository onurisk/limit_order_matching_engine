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


def report_order(message: str, price: Decimal, amount: int):
    print(f"{message} {amount} @ {price}\n")


def print_orderbook():
    print("Asks:")
    if not asks:
        print("  None")
    else:
        for k,v in asks.items():
            print(f"  {v} @ {k}\n")
    print("Bids:")
    if not bids:
        print("  None\n")
    else:
        for k,v in bids.items():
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
        for k,v in matching_orders.items():
            while v and amount > 0:
                current_amount = v[0]
                to_fill = min(current_amount, amount)
                if current_amount > amount:
                    v[0] -= amount
                    amount = 0
                elif current_amount == amount:
                    v.pop(0)
                    amount = 0
                elif current_amount < amount:
                    v.pop(0)
                    amount -= current_amount
                if not v: del asks[k]
                report_order("Bought", k, to_fill)
                if amount == 0: break
        if amount > 0:
            bids[price].append(amount)
            report_order("Placed bid", price, amount)

    if action is Action.SELL:
            matching_orders: dict[Decimal, list[int]] = {
                k: v for k, v in bids.items() if k >= price
                }
            matching_orders = dict(sorted(matching_orders.items(), reverse=True))
            for k,v in matching_orders.items():
                while v and amount > 0:
                    current_amount = v[0]
                    to_fill = min(current_amount, amount)
                    if current_amount > amount:
                        v[0] -= amount
                        amount = 0
                    elif current_amount == amount:
                        v.pop(0)
                        amount = 0
                    elif current_amount < amount:
                        v.pop(0)
                        amount -= current_amount
                    if not v: del bids[k]
                    report_order("Sold", k, to_fill)
                    if amount == 0: break
            if amount > 0:
                asks[price].append(amount)
                report_order("Placed ask", price, amount)


def run_cli() -> None:
    if sys.stdin.isatty():
        print("Welcome to Limit Order Matching Engine!\n")
        print("Exit whenever by typing 'exit'.")
        
        while True:
            try:
                action_input = input("Type 'buy' or 'sell' for desired order type: ").strip().lower()
                if action_input == "exit": break
                if action_input not in ("buy", "sell"):
                    print("Invalid action. Please try again.")
                    continue
                    
                price_input = input("Price: ").strip()
                if price_input == "exit": break
        
                amount_input = input("Amount: ").strip()
                if amount_input == "exit": break
                print()
        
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
    else:
        while True:
            try:
                action_input = input().strip().lower()
                if action_input == "exit": break
                if action_input not in ("buy", "sell"):
                    print("Invalid action. Please try again.")
                    continue
                    
                price_input = input().strip()
                if price_input == "exit": break
        
                amount_input = input().strip()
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