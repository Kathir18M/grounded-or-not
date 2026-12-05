"""A small, deterministic checker for claim support in reference text.

This is lexical verification rather than natural-language inference. It is
designed to explain its decisions and to prefer PARTIAL when wording overlaps
but material details differ.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any


class Verdict(str, Enum):
    SUPPORTED = "SUPPORTED"
    UNSUPPORTED = "UNSUPPORTED"
    PARTIAL = "PARTIAL"


_WORD_RE = re.compile(r"[a-z]+(?:'[a-z]+)?|\d+(?:[.,]\d+)?(?:%|st|nd|rd|th)?", re.I)
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_NEGATIONS = {"not", "no", "never", "without", "cannot", "can't", "isn't", "aren't", "doesn't", "don't", "won't", "n't"}
_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "than", "to", "of", "in", "on", "at", "by", "for", "from", "with", "within", "into", "as", "is", "are", "was", "were", "be", "been", "being", "can", "could", "may", "might", "will", "would", "should", "must", "do", "does", "did", "has", "have", "had", "this", "that", "these", "those", "it", "they", "their", "we", "you", "your", "our", "customers", "customer",
}


@dataclass(frozen=True)
class ClaimResult:
    claim: str
    verdict: Verdict
    explanation: str
    evidence: list[str]

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["verdict"] = self.verdict.value
        return result


def split_claims(answer: str) -> list[str]:
    """Split answer text into sentence-level claims, preserving punctuation."""
    return [part.strip() for part in _SENTENCE_RE.split(answer.strip()) if part.strip()]


def _tokens(text: str) -> list[str]:
    words = [match.group(0).lower() for match in _WORD_RE.finditer(text)]
    # Keep negation and numeric tokens distinct; fold simple plurals for better
    # recall without pulling in a stemming dependency.
    return [word[:-1] if word.endswith("s") and len(word) > 3 and not word.endswith("ss") else word for word in words]


def _numbers(text: str) -> set[str]:
    return {match.group(0).lower().replace(",", "") for match in re.finditer(r"\b\d+(?:[.,]\d+)?(?:%|st|nd|rd|th)?\b", text, re.I)}


def _has_negation(tokens: list[str]) -> bool:
    return any(token in _NEGATIONS or token.endswith("n't") for token in tokens)


def _content(tokens: list[str]) -> set[str]:
    return {token for token in tokens if token not in _STOPWORDS and token not in _NEGATIONS and token not in {"n't"}}


def verify_claim(claim: str, reference: str) -> ClaimResult:
    claim_tokens = _tokens(claim)
    ref_sentences = [s.strip() for s in _SENTENCE_RE.split(reference.strip()) if s.strip()]
    claim_content = _content(claim_tokens)
    claim_numbers = _numbers(claim)
    claim_negated = _has_negation(claim_tokens)

    best: tuple[float, str, set[str], set[str], bool] | None = None
    for sentence in ref_sentences:
        ref_tokens = _tokens(sentence)
        ref_content = _content(ref_tokens)
        overlap = claim_content & ref_content
        # Material-detail coverage is measured against claim content. Numbers
        # and negation are checked separately because token overlap is unsafe.
        coverage = len(overlap) / max(1, len(claim_content))
        candidate = (coverage, sentence, overlap, _numbers(sentence), _has_negation(ref_tokens))
        if best is None or candidate[0] > best[0]:
            best = candidate

    if best is None or not claim_content:
        return ClaimResult(claim, Verdict.UNSUPPORTED, "No comparable factual evidence was found in the reference.", [])

    coverage, sentence, overlap, ref_numbers, ref_negated = best
    evidence = [sentence] if overlap else []
    if not overlap:
        return ClaimResult(claim, Verdict.UNSUPPORTED, "The reference contains no meaningful matching details for this claim.", [])

    # Numbers in the claim must be present in the supporting sentence. A
    # differing value is a conflict when the underlying subject overlaps.
    missing_numbers = claim_numbers - ref_numbers
    negation_conflict = claim_negated != ref_negated
    if negation_conflict:
        return ClaimResult(claim, Verdict.PARTIAL, "The reference discusses the same subject, but its negation or polarity differs from the claim.", evidence)
    if missing_numbers:
        return ClaimResult(claim, Verdict.PARTIAL, f"The reference discusses the same subject but does not support the stated number(s): {', '.join(sorted(missing_numbers))}.", evidence)

    # Strong lexical coverage is required, and claims must not add content
    # absent from the evidence (e.g. 'every' or an extra condition).
    if coverage >= 0.8 and claim_content <= _content(_tokens(sentence)):
        return ClaimResult(claim, Verdict.SUPPORTED, "The reference contains the claim's key details, including its stated conditions and numbers.", evidence)
    if len(overlap) >= 2 and coverage >= 0.2:
        return ClaimResult(claim, Verdict.PARTIAL, "The reference supports some key details, but the claim adds or changes details that are not established by the evidence.", evidence)
    return ClaimResult(claim, Verdict.UNSUPPORTED, "The limited word overlap does not establish that the reference supports this claim.", evidence)


def verify_answer(reference: str, answer: str) -> dict[str, Any]:
    """Verify each sentence-level claim and return JSON-serializable output."""
    claims = [verify_claim(claim, reference).to_dict() for claim in split_claims(answer)]
    return {"claims": claims, "summary": {"total": len(claims), "supported": sum(c["verdict"] == Verdict.SUPPORTED.value for c in claims), "partial": sum(c["verdict"] == Verdict.PARTIAL.value for c in claims), "unsupported": sum(c["verdict"] == Verdict.UNSUPPORTED.value for c in claims)}}

