from datetime import datetime
from zoneinfo import ZoneInfo

from src.publish.prep import add_badges as add_badges_module
from src.publish.prep.add_badges import add_category, add_date_on_top, get_date_to_show


def test_get_date_to_show(monkeypatch):
    def mock_get_now_datetime():
        local_tz = ZoneInfo("localtime")
        return datetime(tzinfo=local_tz, year=2026, month=11, day=18)

    monkeypatch.setattr(add_badges_module, "get_now_datetime", mock_get_now_datetime)

    result = get_date_to_show()
    expected_result = "18 - 11 - 2026"
    assert result == expected_result


def test_get_date_to_show_none(monkeypatch):
    def mock_get_now_datetime():
        return None

    monkeypatch.setattr(add_badges_module, "get_now_datetime", mock_get_now_datetime)

    result = get_date_to_show()
    expected_result = ""
    assert result == expected_result


def test_get_date_to_show_fail(monkeypatch):
    def mock_get_now_datetime():
        return 0 / 0

    monkeypatch.setattr(add_badges_module, "get_now_datetime", mock_get_now_datetime)

    result = get_date_to_show()
    expected_result = ""
    assert result == expected_result


def test_add_date_on_top():
    class MockDraw:
        def text(self, position, text, fill, font):
            pass

    draw = MockDraw()
    result = add_date_on_top(draw)
    assert result


def test_add_date_on_top_fail():
    class MockDraw:
        def text(self, position, text, fill, font):
            return 0 / 0

    result = add_date_on_top(MockDraw())
    assert result == False


def test_add_category(monkeypatch):
    class MockDraw:
        def __init__(self) -> None:
            self.bg_box = None

        def textbbox(self, position, text, font):
            return (1, 2, 3, 4)

        def rounded_rectangle(self, bg_box, radius, fill):
            self.bg_box = bg_box

        def text(self, position, category, font, fill):
            pass

    position = [5, 9]
    draw = MockDraw()

    result = add_category(draw, {"name": "toto", "color": (22, 55, 6)}, position)

    expected_result = 36
    expected_bg_box = (-7, -3, 19, 23)

    assert expected_result == result
    assert expected_bg_box == draw.bg_box


def test_add_category_fail(monkeypatch):
    class MockDraw:
        def __init__(self) -> None:
            self.bg_box = None

        def textbbox(self, position, text, font):
            return (1, 2, 3, 4)

        def rounded_rectangle(self, bg_box, radius, fill):
            self.bg_box = bg_box

        def text(self, position, category, font, fill):
            return 0 / 0

    position = [5, 9]
    draw = MockDraw()

    result = add_category(draw, {"name": "toto", "color": (22, 55, 6)}, position)
    expected_result = None
    assert expected_result == result
