from decimal import Decimal
from collections import deque
import pytest
from limit_order_matching_engine import action, matching_engine


@pytest.fixture
def empty_order_book():
    return matching_engine.OrderBook()


# Validation Tests

@pytest.fixture
def validation_tests_orderbook_setup(empty_order_book):
    empty_order_book._asks[Decimal("110")] = deque([5])
    empty_order_book._bids[Decimal("100")] = deque([5])
    return empty_order_book


def assert_order_book_unchanged(order_book: matching_engine.OrderBook):
    asks, bids = order_book.get_order_book()
    assert asks == {Decimal("110"): (5,)}
    assert bids == {Decimal("100"): (5,)}
    

@pytest.mark.parametrize("price", [
    Decimal("Infinity"),
    Decimal("-Infinity"),
    Decimal("-1"),
    Decimal("0"),
    5,
    Decimal("NaN"),
    ])
def test_invalid_price(price, validation_tests_orderbook_setup):
    with pytest.raises(ValueError, match="Invalid price."):
        validation_tests_orderbook_setup.place_limit_order(action.Action.BUY, price, 10)

    assert_order_book_unchanged(validation_tests_orderbook_setup)

@pytest.mark.parametrize("amount", ["s", True, -1, 0, 1.5])
def test_invalid_amount(amount, validation_tests_orderbook_setup):
    with pytest.raises(ValueError, match="Invalid amount."):
        validation_tests_orderbook_setup.place_limit_order(action.Action.BUY, Decimal("110"), amount)

    assert_order_book_unchanged(validation_tests_orderbook_setup)


@pytest.mark.parametrize("current_action", ["CANCEL", "BUY", -1])
def test_invalid_action(current_action, validation_tests_orderbook_setup):
    with pytest.raises(ValueError, match="Invalid action."):
        validation_tests_orderbook_setup.place_limit_order(current_action, Decimal("110"), 1)
    
    assert_order_book_unchanged(validation_tests_orderbook_setup)


# Snapshot Tests

def test_snapshot_modification_does_not_change_orderbook(validation_tests_orderbook_setup):
    asks, bids = validation_tests_orderbook_setup.get_order_book()
    asks[Decimal("110")] = deque([10])
    bids[Decimal("100")] = deque([40])

    assert_order_book_unchanged(validation_tests_orderbook_setup)


def test_snapshot_does_not_update(empty_order_book):
    asks, bids = empty_order_book.get_order_book()

    empty_order_book._asks[Decimal("110")] = deque([5])
    empty_order_book._bids[Decimal("100")] = deque([5])

    assert asks == {}
    assert bids == {}




# Order Matching Tests

@pytest.fixture(params=[action.Action.BUY, action.Action.SELL])
def order_setup(request, empty_order_book):
    if request.param is action.Action.BUY:
        return empty_order_book, request.param, action.Action.SELL, empty_order_book._bids, empty_order_book._asks
    elif request.param is action.Action.SELL:
        return empty_order_book, request.param, action.Action.BUY, empty_order_book._asks, empty_order_book._bids


def test_order_added_to_empty_book(order_setup):
    order_book, current_action, _, current_book, opposite_book = order_setup
    fills = order_book.place_limit_order(current_action, Decimal("100"), 10)

    assert current_book[Decimal("100")] == deque([10])
    assert opposite_book == {}
    assert fills == []


def test_orders_full_match(order_setup):
    order_book, current_action, _, current_book, opposite_book = order_setup
    opposite_book[Decimal("100")] = deque([10])

    fills = order_book.place_limit_order(current_action, Decimal("100"), 10)

    with pytest.raises(KeyError):
        opposite_book[Decimal("100")]
    assert current_book == {}
    assert fills == [(100, 10)]


def test_order_partial_match(order_setup):
    order_book, action, _, current_book, opposite_book = order_setup
    opposite_book[Decimal("100")] = deque([10])

    fills = order_book.place_limit_order(action, Decimal("100"), 4)

    assert opposite_book[Decimal("100")] == deque([6])
    assert current_book == {}
    assert fills == [(100, 4)]


def test_order_makes_consecutive_matches(order_setup):
    order_book, action, _, current_book, opposite_book = order_setup
    opposite_book[Decimal("100")] = deque([5, 5, 10])
    
    fills = order_book.place_limit_order(action, Decimal("100"), 11)
    
    assert opposite_book[Decimal("100")] == deque([9])
    assert current_book == {}
    assert fills == [(100, 5), (100, 5), (100, 1)]


def test_order_exhausts_price_levels_and_creates_new_entry(order_setup):
    order_book, action, _, current_book, opposite_book = order_setup
    opposite_book[Decimal("100")] = deque([5])
    
    fills = order_book.place_limit_order(action, Decimal("100"), 6)
    
    with pytest.raises(KeyError):
        opposite_book[Decimal("100")]
    assert current_book[Decimal("100")] == deque([1])
    assert fills == [(100, 5)]


def test_order_respects_time_priority(order_setup):
    order_book, action, opposite_action, current_book, opposite_book = order_setup
    order_book.place_limit_order(opposite_action, Decimal("100"), 5)
    order_book.place_limit_order(opposite_action, Decimal("100"), 10)

    fills = order_book.place_limit_order(action, Decimal("100"), 3)

    assert opposite_book[Decimal("100")] == deque([2, 10])
    assert current_book == {}
    assert fills == [(100, 3)]


# BUY

def test_buy_order_does_not_match_higher_ask(empty_order_book):
    empty_order_book._asks[Decimal("110")] = deque([5])

    fills = empty_order_book.place_limit_order(action.Action.BUY, Decimal("100"), 5)

    assert empty_order_book._asks[Decimal("110")] == deque([5])
    assert empty_order_book._bids[Decimal("100")] == deque([5])
    assert fills == []


def test_buy_order_respects_price_priority(empty_order_book):
    empty_order_book.place_limit_order(action.Action.SELL, Decimal("105"), 10)
    empty_order_book.place_limit_order(action.Action.SELL, Decimal("100"), 10)

    fills = empty_order_book.place_limit_order(action.Action.BUY, Decimal("105"), 4)

    assert empty_order_book._asks[Decimal("100")] == deque([6])
    assert empty_order_book._asks[Decimal("105")] == deque([10])
    assert fills == [(100, 4)]


def test_buy_order_makes_different_price_level_buys(empty_order_book):
    empty_order_book._asks[Decimal("100")] = deque([5])
    empty_order_book._asks[Decimal("101")] = deque([5])

    fills = empty_order_book.place_limit_order(action.Action.BUY, Decimal("102"), 6)

    with pytest.raises(KeyError):
        empty_order_book._asks[Decimal("100")]
    assert empty_order_book._asks[Decimal("101")] == deque([4])
    assert fills == [(100, 5), (101, 1)]


def test_buy_order_stops_at_unacceptable_price(empty_order_book):
    empty_order_book._asks[Decimal("100")] = deque([5])
    empty_order_book._asks[Decimal("102")] = deque([5])

    fills = empty_order_book.place_limit_order(action.Action.BUY, Decimal("101"), 6)

    with pytest.raises(KeyError):
        empty_order_book._asks[Decimal("100")]
    assert empty_order_book._asks[Decimal("102")] == deque([5])
    assert empty_order_book._bids[Decimal("101")] == deque([1])
    assert fills == [(100, 5)]


# SELL

def test_sell_order_does_not_match_lower_bid(empty_order_book):
    empty_order_book._bids[Decimal("100")] = deque([5])

    fills = empty_order_book.place_limit_order(action.Action.SELL, Decimal("110"), 5)

    assert empty_order_book._asks[Decimal("110")] == deque([5])
    assert empty_order_book._bids[Decimal("100")] == deque([5])
    assert fills == []


def test_sell_order_respects_price_priority(empty_order_book):
    empty_order_book.place_limit_order(action.Action.BUY, Decimal("100"), 10)
    empty_order_book.place_limit_order(action.Action.BUY, Decimal("105"), 10)

    fills = empty_order_book.place_limit_order(action.Action.SELL, Decimal("100"), 4)

    assert empty_order_book._bids[Decimal("100")] == deque([10])
    assert empty_order_book._bids[Decimal("105")] == deque([6])
    assert fills == [(105, 4)]


def test_sell_order_makes_different_price_level_sells(empty_order_book):
    empty_order_book._bids[Decimal("100")] = deque([5])
    empty_order_book._bids[Decimal("101")] = deque([5])

    fills = empty_order_book.place_limit_order(action.Action.SELL, Decimal("99"), 6)

    with pytest.raises(KeyError):
        empty_order_book._bids[Decimal("101")]
    assert empty_order_book._bids[Decimal("100")] == deque([4])
    assert fills == [(101, 5), (100, 1)]


def test_sell_order_stops_at_unacceptable_price(empty_order_book):
    empty_order_book._bids[Decimal("100")] = deque([5])
    empty_order_book._bids[Decimal("102")] = deque([5])

    fills = empty_order_book.place_limit_order(action.Action.SELL, Decimal("101"), 6)

    with pytest.raises(KeyError):
        empty_order_book._bids[Decimal("102")]
    assert empty_order_book._bids[Decimal("100")] == deque([5])
    assert empty_order_book._asks[Decimal("101")] == deque([1])
    assert fills == [(102, 5)]