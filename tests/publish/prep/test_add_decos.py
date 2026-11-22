from typing import Any, cast

from src.publish.prep import add_decos as add_decos_module
from src.publish.prep.add_decos import (
    get_icon,
    get_icons,
)


def test_get_icon(monkeypatch):
    class MockResponse:
        def json(self):
            return {"icons": [f"pre_{i}:ico_{i}" for i in range(5)]}

    class MockRequests:
        @classmethod
        def get(cls, url, params):
            return MockResponse()

    def mock_iconify_to_png(prefix, name):
        if prefix != "pre_2":
            return f"im_{name}"

    monkeypatch.setattr(add_decos_module, "requests", MockRequests)
    monkeypatch.setattr(add_decos_module, "iconify_to_png", mock_iconify_to_png)

    result = cast(Any, get_icon)("name")
    expected_result = ["im_ico_0", "im_ico_1", "im_ico_3"]
    assert result == expected_result


def test_get_icon_fail(monkeypatch):
    class MockResponse:
        def json(self):
            return {"icons": [f"pre_{i}:ico_{i}" for i in range(5)]}

    class MockRequests:
        @classmethod
        def get(cls, url, params):
            return 0 / 0

    def mock_iconify_to_png(prefix, name):
        if prefix != "pre_2":
            return f"im_{name}"

    monkeypatch.setattr(add_decos_module, "requests", MockRequests)
    monkeypatch.setattr(add_decos_module, "iconify_to_png", mock_iconify_to_png)

    result = cast(Any, get_icon)("name")
    expected_result = []
    assert result == expected_result


def test_get_icons(monkeypatch):
    class MockImage(str):
        pass

    def mock_get_icon(icon_name):
        if icon_name != "name_3" and icon_name != "name_1":
            return [f"ico_{icon_name}_{i}" for i in range(4)]
        return []

    monkeypatch.setattr(add_decos_module, "Image", MockImage)
    monkeypatch.setattr(add_decos_module, "get_icon", mock_get_icon)

    result = cast(Any, get_icons)([f"name_{i}" for i in range(5)])
    expected_result = [
        "ico_name_0_0",
        "ico_name_0_1",
        "ico_name_0_2",
        "ico_name_0_3",
        "ico_name_2_0",
        "ico_name_2_1",
        "ico_name_2_2",
        "ico_name_2_3",
        "ico_name_4_0",
        "ico_name_4_1",
        "ico_name_4_2",
        "ico_name_4_3",
    ]
    assert set(result) == set(expected_result)