from src.publish.prep.add_content import (
    add_actu_title,
    add_sub_title,
    wrap_text,
)


def test_add_actu_title(monkeypatch):
    class MockDraw:
        def __init__(self) -> None:
            self.bg_box = None

        def textbbox(self, position, text, font):
            return (17, 23, 34, 48)

        def rounded_rectangle(self, bg_box, radius, fill):
            self.bg_box = bg_box

        def text(self, position, category, font, fill):
            pass

    draw = MockDraw()

    result = add_actu_title(draw, "This is My title")

    expected_result = True
    expected_bg_box = (88, 288, 129, 337)

    assert expected_result == result
    assert expected_bg_box == draw.bg_box


def test_add_actu_title_fail(monkeypatch):
    class MockDraw:
        def __init__(self) -> None:
            self.bg_box = None

        def textbbox(self, position, text, font):
            return 0 / 0

        def rounded_rectangle(self, bg_box, radius, fill):
            self.bg_box = bg_box

        def text(self, position, category, font, fill):
            pass

    draw = MockDraw()

    result = add_actu_title(draw, "This is My title")

    expected_result = False
    assert expected_result == result


def test_add_sub_title():
    class MockDraw:
        def __init__(self) -> None:
            self.bg_box = None

        def textbbox(self, position, text, font):
            return (17, 23, 34, 48)

        def rounded_rectangle(self, bg_box, radius, fill):
            self.bg_box = bg_box

        def text(self, position, category, font, fill):
            pass

    draw = MockDraw()

    result = add_sub_title(draw, "This is My sub title")

    expected_result = True
    expected_bg_box = (88, 348, 129, 397)

    assert expected_result == result
    assert expected_bg_box == draw.bg_box


def test_add_sub_title_fail():
    class MockDraw:
        def __init__(self) -> None:
            self.bg_box = None

        def textbbox(self, position, text, font):
            return 0 / 0

        def rounded_rectangle(self, bg_box, radius, fill):
            self.bg_box = bg_box

        def text(self, position, category, font, fill):
            pass

    draw = MockDraw()

    result = add_sub_title(draw, "This is My sub title")

    expected_result = False

    assert expected_result == result


def test_wrap_text():
    class MockDraw:
        def __init__(self) -> None:
            self.bg_box = None

        def textlength(self, text, font):
            return len(text)

    draw = MockDraw()
    result = wrap_text(draw, "here is the text to wrap.", "font", 4)
    expected_result = "here\nis\nthe\ntext\nto\nwrap."

    assert result == expected_result


def test_wrap_text_fail():
    class MockDraw:
        def __init__(self) -> None:
            self.bg_box = None

        def textlength(self, text, font):
            return 0 / 0

    draw = MockDraw()
    result = wrap_text(draw, "here is the text to wrap.", "font", 4)

    assert result is None
