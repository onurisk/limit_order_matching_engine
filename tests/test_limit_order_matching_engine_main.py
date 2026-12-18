from sortedcontainers import SortedDict
from decimal import Decimal
from collections import deque
import pytest
from limit_order_matching_engine import main


@pytest.fixture(autouse=True)
def empty_order_book(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(main, "asks", SortedDict())
    monkeypatch.setattr(main, "bids", SortedDict())


# Validation Tests

@pytest.fixture
def validation_tests_orderbook_setup():
    main.asks[Decimal("110")] = deque([5])
    main.bids[Decimal("100")] = deque([5])


def assert_order_book_unchanged():
    assert main.asks == {Decimal("110"): deque([5])}
    assert main.bids == {Decimal("100"): deque([5])}
    

@pytest.mark.parametrize("price", [
    Decimal("Infinity"),
    Decimal("-Infinity"),
    Decimal("-1"),
    Decimal("0"),
    5,
    Decimal("NaN"),
    ])
def test_invalid_price(price, validation_tests_orderbook_setup):
    with pytest.raises(ValueError):
        main.place_limit_order(main.Action.BUY, price, 10)

    assert_order_book_unchanged()

@pytest.mark.parametrize("amount", ["s", True, -1, 0, 1.5])
def test_invalid_amount(amount, validation_tests_orderbook_setup):
    with pytest.raises(ValueError):
        main.place_limit_order(main.Action.BUY, Decimal("110"), amount)

    assert_order_book_unchanged()


@pytest.mark.parametrize("action", ["CANCEL", "BUY", -1])
def test_invalid_action(action, validation_tests_orderbook_setup):
    with pytest.raises(ValueError):
        main.place_limit_order(action, Decimal("110"), 1)
    
    assert_order_book_unchanged()


# Order Matching Tests

@pytest.fixture(params=[main.Action.BUY, main.Action.SELL])
def order_setup(request):
    if request.param is main.Action.BUY:
        return request.param, main.Action.SELL, main.bids, main.asks
    elif request.param is main.Action.SELL:
        return request.param, main.Action.BUY, main.asks, main.bids


def test_order_added_to_empty_book(order_setup):
    action, _, current_book, opposite_book = order_setup
    main.place_limit_order(action, Decimal("100"), 10)
    
    assert current_book[Decimal("100")] == deque([10])
    assert opposite_book == {}


def test_orders_full_match(order_setup):
    action, _, current_book, opposite_book = order_setup
    opposite_book[Decimal("100")] = deque([10])

    main.place_limit_order(action, Decimal("100"), 10)

    with pytest.raises(KeyError):
        opposite_book[Decimal("100")]
    assert current_book == {}


def test_order_partial_match(order_setup):
    action, _, current_book, opposite_book = order_setup
    opposite_book[Decimal("100")] = deque([10])

    main.place_limit_order(action, Decimal("100"), 4)

    assert opposite_book[Decimal("100")] == deque([6])
    assert current_book == {}


def test_order_makes_consecutive_matches(order_setup):
    action, _, current_book, opposite_book = order_setup
    opposite_book[Decimal("100")] = deque([5, 5, 10])
    
    main.place_limit_order(action, Decimal("100"), 11)
    
    assert opposite_book[Decimal("100")] == deque([9])
    assert current_book == {}


def test_order_exhausts_price_levels_and_creates_new_entry(order_setup):
    action, _, current_book, opposite_book = order_setup
    opposite_book[Decimal("100")] = deque([5])
    
    main.place_limit_order(action, Decimal("100"), 6)
    
    with pytest.raises(KeyError):
        opposite_book[Decimal("100")]
    assert current_book[Decimal("100")] == deque([1])


def test_order_respects_time_priority(order_setup):
    action, opposite_action, current_book, opposite_book = order_setup
    main.place_limit_order(opposite_action, Decimal("100"), 5)
    main.place_limit_order(opposite_action, Decimal("100"), 10)

    main.place_limit_order(action, Decimal("100"), 3)

    assert opposite_book[Decimal("100")] == deque([2, 10])
    assert current_book == {}


# BUY

def test_buy_order_does_not_match_higher_ask():
    main.asks[Decimal("110")] = deque([5])

    main.place_limit_order(main.Action.BUY, Decimal("100"), 5)

    assert main.asks[Decimal("110")] == deque([5])
    assert main.bids[Decimal("100")] == deque([5])


def test_buy_order_respects_price_priority():
    main.place_limit_order(main.Action.SELL, Decimal("105"), 10)
    main.place_limit_order(main.Action.SELL, Decimal("100"), 10)

    main.place_limit_order(main.Action.BUY, Decimal("105"), 4)

    assert main.asks[Decimal("100")] == deque([6])
    assert main.asks[Decimal("105")] == deque([10])


def test_buy_order_makes_different_price_level_buys():
    main.asks[Decimal("100")] = deque([5])
    main.asks[Decimal("101")] = deque([5])

    main.place_limit_order(main.Action.BUY, Decimal("102"), 6)

    with pytest.raises(KeyError):
        main.asks[Decimal("100")]
    assert main.asks[Decimal("101")] == deque([4])


def test_buy_order_stops_at_unacceptable_price():
    main.asks[Decimal("100")] = deque([5])
    main.asks[Decimal("102")] = deque([5])

    main.place_limit_order(main.Action.BUY, Decimal("101"), 6)

    with pytest.raises(KeyError):
        main.asks[Decimal("100")]
    assert main.asks[Decimal("102")] == deque([5])
    assert main.bids[Decimal("101")] == deque([1])


# SELL

def test_sell_order_does_not_match_lower_bid():
    main.bids[Decimal("100")] = deque([5])

    main.place_limit_order(main.Action.SELL, Decimal("110"), 5)

    assert main.asks[Decimal("110")] == deque([5])
    assert main.bids[Decimal("100")] == deque([5])


def test_sell_order_respects_price_priority():
    main.place_limit_order(main.Action.BUY, Decimal("100"), 10)
    main.place_limit_order(main.Action.BUY, Decimal("105"), 10)

    main.place_limit_order(main.Action.SELL, Decimal("100"), 4)

    assert main.bids[Decimal("100")] == deque([10])
    assert main.bids[Decimal("105")] == deque([6])


def test_sell_order_makes_different_price_level_sells():
    main.bids[Decimal("100")] = deque([5])
    main.bids[Decimal("101")] = deque([5])

    main.place_limit_order(main.Action.SELL, Decimal("99"), 6)

    with pytest.raises(KeyError):
        main.bids[Decimal("101")]
    assert main.bids[Decimal("100")] == deque([4])


def test_sell_order_stops_at_unacceptable_price():
    main.bids[Decimal("100")] = deque([5])
    main.bids[Decimal("102")] = deque([5])

    main.place_limit_order(main.Action.SELL, Decimal("101"), 6)

    with pytest.raises(KeyError):
        main.bids[Decimal("102")]
    assert main.bids[Decimal("100")] == deque([5])
    assert main.asks[Decimal("101")] == deque([1])