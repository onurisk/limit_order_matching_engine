from decimal import Decimal
from collections import deque
from sortedcontainers import SortedDict
from .action import Action


class OrderBook:
    def __init__(self) -> None:
        self._asks: SortedDict[Decimal, deque[int]] = SortedDict()
        self._bids: SortedDict[Decimal, deque[int]] = SortedDict()


    def __create_snapshot(self, book: SortedDict[Decimal, deque[int]]):
        snapshot = {}
        for resting_price, resting_quantities in book.items():
            snapshot[resting_price] = tuple(resting_quantities)
        
        return snapshot


    def get_order_book(self) -> tuple[dict[Decimal, tuple[int, ...]], dict[Decimal, tuple[int, ...]]]:
        asks = self.__create_snapshot(self._asks)
        bids = self.__create_snapshot(self._bids)

        return asks, bids
    
    
    def place_limit_order(
            self,
            action: Action,
            price: Decimal, 
            amount: int
        ) -> list[tuple[Decimal, int]]:
        if type(price) is not Decimal or not price.is_finite() or price <= 0:
            raise ValueError("Invalid price.")
        if type(amount) is not int or amount <= 0:
            raise ValueError("Invalid amount.")
        if not isinstance(action, Action):
            raise ValueError("Invalid action.")

        current_book, opposite_book, best_level_index = (self._bids, self._asks, 0) if action is Action.BUY else (self._asks, self._bids, -1)
        order_reports: list[tuple[Decimal, int]] = []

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
                order_reports.append((resting_price, fill_quantity))

            if not resting_quantities: del opposite_book[resting_price]

        if amount > 0:
            if price in current_book:
                current_book[price].append(amount)
            else:
                current_book[price] = deque([amount])

        return order_reports