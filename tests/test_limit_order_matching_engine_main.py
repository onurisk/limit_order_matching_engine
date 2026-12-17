from sortedcontainers import SortedDict
from decimal import Decimal, InvalidOperation
from collections import deque
import pytest
from limit_order_matching_engine import main


@pytest.fixture(autouse=True)
def empty_order_book(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(main, "asks", SortedDict())
    monkeypatch.setattr(main, "bids", SortedDict())


@pytest.mark.parametrize("price, expected_error", [
    (Decimal("Infinity"), ValueError),
    (Decimal("-Infinity"), ValueError),
    (Decimal("-1"), ValueError),
    (Decimal("0"), ValueError),
    (5, ValueError),
    (Decimal("NaN"), InvalidOperation),
    ])
def test_invalid_price(price, expected_error):
    main.asks[Decimal("110")] = deque([5])
    main.bids[Decimal("100")] = deque([5])

    with pytest.raises(expected_error):
        main.place_limit_order(main.Action.BUY, price, 10)

    assert main.asks == {Decimal("110"): deque([5])}
    assert main.bids == {Decimal("100"): deque([5])}


@pytest.mark.parametrize("amount, expected_error", [
    ("s", ValueError),
    (True, ValueError),
    (-1, ValueError),
    (0, ValueError),
    (1.5, ValueError),
    ])
def test_invalid_amount(amount, expected_error):
    main.asks[Decimal("110")] = deque([5])
    main.bids[Decimal("100")] = deque([5])

    with pytest.raises(expected_error):
        main.place_limit_order(main.Action.BUY, Decimal("10"), amount)

    assert main.asks == {Decimal("110"): deque([5])}
    assert main.bids == {Decimal("100"): deque([5])}


@pytest.mark.parametrize("action, expected_error", [
    ("CANCEL", ValueError),
    ("BUY", ValueError),
    (-1, ValueError),
    ])
def test_invalid_action(action, expected_error):
    main.asks[Decimal("110")] = deque([5])
    main.bids[Decimal("100")] = deque([5])
    
    with pytest.raises(expected_error):
        main.place_limit_order(action, Decimal("10"), 1)
    
    assert main.asks == {Decimal("110"): deque([5])}
    assert main.bids == {Decimal("100"): deque([5])}


# BUY

def test_buy_order_added_to_empty_book():
    main.place_limit_order(main.Action.BUY, Decimal("100"), 10)

    assert main.bids[Decimal("100")] == deque([10])
    assert dict(main.asks) == {}


def test_buy_order_does_not_match_higher_ask():
    main.asks[Decimal("110")] = deque([5])

    main.place_limit_order(main.Action.BUY, Decimal("100"), 5)

    assert main.asks[Decimal("110")] == deque([5])
    assert main.bids[Decimal("100")] == deque([5])


def test_buy_order_fully_matches_ask():
    main.asks[Decimal("100")] = deque([10])

    main.place_limit_order(main.Action.BUY, Decimal("100"), 10)

    with pytest.raises(KeyError):
        main.asks[Decimal("100")]
    assert main.bids == {}


def test_buy_order_partially_matches_ask():
    main.asks[Decimal("100")] = deque([10])

    main.place_limit_order(main.Action.BUY, Decimal("100"), 4)

    assert main.asks[Decimal("100")] == deque([6])
    assert dict(main.bids) == {}


def test_buy_order_respects_price_priority():
    main.place_limit_order(main.Action.SELL, Decimal("105"), 10)
    main.place_limit_order(main.Action.SELL, Decimal("100"), 10)

    main.place_limit_order(main.Action.BUY, Decimal("105"), 4)

    assert main.asks[Decimal("100")] == deque([6])
    assert main.asks[Decimal("105")] == deque([10])


def test_buy_order_respects_time_priority():
    main.place_limit_order(main.Action.SELL, Decimal("100"), 5)
    main.place_limit_order(main.Action.SELL, Decimal("100"), 10)

    main.place_limit_order(main.Action.BUY, Decimal("100"), 3)

    assert main.asks[Decimal("100")] == deque([2, 10])
    assert dict(main.bids) == {}


def test_buy_order_makes_consecutive_buys():
    main.asks[Decimal("100")] = deque([5, 5, 10])
    
    main.place_limit_order(main.Action.BUY, Decimal("100"), 11)
    
    assert main.asks[Decimal("100")] == deque([9])
    assert dict(main.bids) == {}


def test_buy_order_makes_different_price_level_buys():
    main.asks[Decimal("100")] = deque([5])
    main.asks[Decimal("101")] = deque([5])

    main.place_limit_order(main.Action.BUY, Decimal("102"), 6)

    with pytest.raises(KeyError):
        main.asks[Decimal("100")]
    assert main.asks[Decimal("101")] == deque([4])


def test_buy_order_stops_at_unacceptable_price():
    main.asks[Decimal("99")] = deque([5])
    main.asks[Decimal("101")] = deque([5])

    main.place_limit_order(main.Action.BUY, Decimal("100"), 6)

    with pytest.raises(KeyError):
        main.asks[Decimal("99")]
    assert main.asks[Decimal("101")] == deque([5])
    assert main.bids[Decimal("100")] == deque([1])


def test_buy_order_both_completes_and_creates_new_entry():
    main.asks[Decimal("100")] = deque([5])
    
    main.place_limit_order(main.Action.BUY, Decimal("100"), 6)
    
    assert main.bids[Decimal("100")] == deque([1])
    with pytest.raises(KeyError):
        main.asks[Decimal("100")]

# SELL

def test_sell_order_added_to_empty_book():
    main.place_limit_order(main.Action.SELL, Decimal("100"), 10)

    assert main.asks[Decimal("100")] == deque([10])
    assert dict(main.bids) == {}


def test_sell_order_does_not_match_lower_bid():
    main.bids[Decimal("100")] = deque([5])

    main.place_limit_order(main.Action.SELL, Decimal("110"), 5)

    assert main.asks[Decimal("110")] == deque([5])
    assert main.bids[Decimal("100")] == deque([5])


def test_sell_order_fully_matches_bid():
    main.bids[Decimal("100")] = deque([10])

    main.place_limit_order(main.Action.SELL, Decimal("100"), 10)

    with pytest.raises(KeyError):
        main.bids[Decimal("100")]
    assert dict(main.asks) == {}


def test_sell_order_partially_matches_bid():
    main.bids[Decimal("100")] = deque([10])

    main.place_limit_order(main.Action.SELL, Decimal("100"), 4)

    assert main.bids[Decimal("100")] == deque([6])
    assert dict(main.asks) == {}


def test_sell_order_respects_price_priority():
    main.place_limit_order(main.Action.BUY, Decimal("100"), 10)
    main.place_limit_order(main.Action.BUY, Decimal("105"), 10)

    main.place_limit_order(main.Action.SELL, Decimal("100"), 4)

    assert main.bids[Decimal("100")] == deque([10])
    assert main.bids[Decimal("105")] == deque([6])


def test_sell_order_respects_time_priority():
    main.place_limit_order(main.Action.BUY, Decimal("100"), 5)
    main.place_limit_order(main.Action.BUY, Decimal("100"), 10)

    main.place_limit_order(main.Action.SELL, Decimal("100"), 3)

    assert main.bids[Decimal("100")] == deque([2, 10])
    assert dict(main.asks) == {}


def test_sell_order_makes_consecutive_sells():
    main.bids[Decimal("100")] = deque([5, 5, 10])
    
    main.place_limit_order(main.Action.SELL, Decimal("100"), 11)
    
    assert main.bids[Decimal("100")] == deque([9])
    assert dict(main.asks) == {}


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


def test_sell_order_both_completes_and_creates_new_entry():
    main.bids[Decimal("100")] = deque([5])
    
    main.place_limit_order(main.Action.SELL, Decimal("100"), 6)
    
    with pytest.raises(KeyError):
        main.bids[Decimal("100")]
    assert main.asks[Decimal("100")] == deque([1])