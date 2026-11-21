from enum import Enum
from enum import auto
from decimal import Decimal
from collections import defaultdict

class Action(Enum):
    BUY = auto()
    SELL = auto()

bids: dict[Decimal, list[int]] = defaultdict(list)
asks: dict[Decimal, list[int]] = defaultdict(list)

def place_limit_order(action: Action, price: Decimal, amount: int) -> None:
    if action is Action.BUY:
        matching_orders: dict[Decimal, list[int]] = {
            k: v for k, v in asks.items() if k <= price
            }
        while matching_orders and amount > 0:
            min_key = min(matching_orders)
            current_order_amounts = matching_orders[min_key]
            for i, current_amount in enumerate(current_order_amounts):
                if current_amount > amount:
                    asks[min_key][i] -= amount
                    amount = 0
                if current_amount == amount:
                    asks[min_key].pop(i)
                    amount = 0
                if current_amount < amount:
                    asks[min_key].pop(i)
                    amount -= current_amount
                if amount == 0: break
        if amount > 0:
            bids[price].append(amount)

    if action is Action.SELL:
            matching_orders: dict[Decimal, list[int]] = {
                k: v for k, v in bids.items() if k >= price
                }
            while matching_orders and amount > 0:
                max_key = max(matching_orders)
                current_order_amounts = matching_orders[max_key]
                for i, current_amount in enumerate(current_order_amounts):
                    if current_amount > amount:
                        bids[max_key][i] -= amount
                        amount = 0
                    if current_amount == amount:
                        bids[max_key].pop(i)
                        amount = 0
                    if current_amount < amount:
                        bids[max_key].pop(i)
                        amount -= current_amount
                    if amount == 0: break
            if amount > 0:
                asks[price].append(amount)


def main() -> None:
    print("Hello from limit-order-matching-engine!")