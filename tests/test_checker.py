import json
from pathlib import Path

import pytest

from src.checker import Verdict, verify_answer, verify_claim


@pytest.mark.parametrize("case", json.loads((Path(__file__).parents[1] / "examples" / "sample_cases.json").read_text(encoding="utf-8")))
def test_sample_cases(case):
    result = verify_answer(case["reference"], case["answer"])
    assert result["claims"][0]["verdict"] == case["expected"]
    assert result["claims"][0]["explanation"]


def test_negation_conflict_is_partial():
    result = verify_claim("Customers cannot return unused products within 30 days.", "Customers can return unused products within 30 days.")
    assert result.verdict is Verdict.PARTIAL
    assert "negation" in result.explanation


def test_number_conflict_is_partial():
    result = verify_claim("Customers can return unused products within 60 days.", "Customers can return unused products within 30 days.")
    assert result.verdict is Verdict.PARTIAL
    assert "60" in result.explanation


def test_each_sentence_is_returned_as_separate_claim():
    result = verify_answer("The policy allows returns. Shipping is free.", "The policy allows returns. Shipping is free.")
    assert result["summary"]["total"] == 2


def test_unrelated_shared_word_does_not_support_claim():
    result = verify_claim("Returns always include free shipping.", "Returns are accepted within 30 days.")
    assert result.verdict is not Verdict.SUPPORTED
