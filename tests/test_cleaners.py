import sys
from unittest.mock import MagicMock

# Create a dummy inflect module
mock_inflect = MagicMock()
sys.modules["inflect"] = mock_inflect

# Create a dummy unidecode module
mock_unidecode = MagicMock()
sys.modules["unidecode"] = mock_unidecode

# Create a dummy torch module
mock_torch = MagicMock()
sys.modules["torch"] = mock_torch

import pytest

# Setup inflect mock to return strings
mock_engine = MagicMock()
mock_inflect.engine.return_value = mock_engine

def mock_number_to_words(num, **kwargs):
    # This is a simplified version of number_to_words for testing purposes
    # It just needs to return a string so re.sub doesn't fail
    if isinstance(num, str):
        # inflect.number_to_words can take a string for ordinals
        if num == "1st": return "first"
        if num == "2nd": return "second"
        if num == "3rd": return "third"
        if num == "4th": return "fourth"
        return num

    mapping = {
        0: "zero",
        1: "one",
        5: "five",
        8: "eight",
        10: "ten",
        50: "fifty",
        128: "one hundred twenty eight",
        1000: "one thousand",
        10000: "ten thousand",
        2000: "two thousand",
        2008: "two thousand eight",
        1984: "nineteen eighty four", # Special case in _expand_number
    }

    # Handle the special case in _expand_number for years
    if 1000 < num < 3000:
        if num == 2000:
            return "two thousand"
        if 2000 < num < 2010:
            return "two thousand " + mapping.get(num % 100, str(num % 100))
        if num % 100 == 0:
            return mapping.get(num // 100, str(num // 100)) + " hundred"
        # For other 1xxx/2xxx, it uses group=2, but we can just return a fixed string for known test cases
        if num == 1984: return "nineteen eighty four"

    return mapping.get(num, str(num))

mock_engine.number_to_words.side_effect = mock_number_to_words

# Now we can safely import expand_numbers
from synthesizer.utils.cleaners import expand_numbers

@pytest.mark.parametrize("text, expected", [
    ("10", "ten"),
    ("10,000", "ten thousand"),
    ("£10", "ten pounds"),
    ("$10", "ten dollars"),
    ("$10.50", "ten dollars, fifty cents"),
    ("$0.50", "fifty cents"),
    ("10.5", "ten point five"),
    ("1st", "first"),
    ("2nd", "second"),
    ("3rd", "third"),
    ("4th", "fourth"),
    ("1984", "nineteen eighty four"),
    ("2000", "two thousand"),
    ("2008", "two thousand eight"),
])
def test_expand_numbers(text, expected):
    # Note: since we mocked inflect, the output will depend on our mock_number_to_words
    # but it verifies that the regex and the logic in numbers.py are working.
    assert expand_numbers(text) == expected
