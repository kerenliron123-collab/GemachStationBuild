#!/usr/bin/env python3
"""Small, dependency-light CTC prefix beam search with a character n-gram LM.

The decoder consumes frame log-probabilities from the existing GigaAM CTC head.
It does not modify acoustic weights or the production decoder.
"""
from __future__ import annotations

import math
import unicodedata
from collections import Counter, defaultdict
from typing import Iterable, Sequence



def _logadd(a: float, b: float) -> float:
    if a == -math.inf:
        return b
    if b == -math.inf:
        return a
    m = max(a, b)
    return m + math.log(math.exp(a - m) + math.exp(b - m))


def normalize_lm_text(text: str) -> str:
    """Niqqud/punctuation-insensitive normalization while retaining real letters."""
    value = unicodedata.normalize("NFKC", str(text)).lower()
    out: list[str] = []
    for char in value:
        if unicodedata.category(char).startswith("M"):
            continue
        if char.isalnum() or "\u05d0" <= char <= "\u05ea":
            out.append(char)
        elif char.isspace() or char == "▁":
            out.append(" ")
        else:
            out.append(" ")
    return " ".join("".join(out).split())


class CharacterNGramLM:
    """Add-alpha-smoothed character LM trained only from supplied domain text."""

    BOS = "<BOS>"
    EOS = "<EOS>"
    UNK = "<UNK>"

    def __init__(self, texts: Iterable[str], order: int = 4, alpha: float = 0.1):
        if order < 1:
            raise ValueError("order must be >= 1")
        if alpha <= 0:
            raise ValueError("alpha must be > 0")
        self.order = int(order)
        self.alpha = float(alpha)
        self.counts: dict[tuple[str, ...], Counter[str]] = defaultdict(Counter)
        self.vocab: set[str] = {self.EOS, self.UNK, " "}
        self.sentences = 0
        self._bos_state = tuple([self.BOS] * (self.order - 1))
        for text in texts:
            normalized = normalize_lm_text(text)
            if not normalized:
                continue
            chars = list(normalized)
            self.vocab.update(chars)
            sequence = [self.BOS] * (self.order - 1) + chars + [self.EOS]
            for index in range(self.order - 1, len(sequence)):
                context = tuple(sequence[index - self.order + 1:index]) if self.order > 1 else ()
                self.counts[context][sequence[index]] += 1
            self.sentences += 1
        if self.sentences == 0:
            raise ValueError("No non-empty text was supplied to the character LM")
        self.vocab_size = len(self.vocab)

    def advance(self, state: tuple[str, ...], token: str, word_boundary_bonus: float = 0.0):
        """Consume a tokenizer piece and return (new_state, incremental_log_score)."""
        piece = str(token).replace("▁", " ")
        has_leading_space = bool(piece) and piece[0].isspace()
        has_trailing_space = bool(piece) and piece[-1].isspace()
        normalized = normalize_lm_text(piece)
        # Preserve SentencePiece word-start markers at piece boundaries; the
        # general text normalizer intentionally trims leading/trailing spaces.
        if not normalized and (has_leading_space or has_trailing_space):
            normalized = " "
        elif normalized:
            normalized = (" " if has_leading_space else "") + normalized
            if has_trailing_space and not normalized.endswith(" "):
                normalized += " "
        score = 0.0
        context = state
        for char in normalized:
            symbol = char if char in self.vocab else self.UNK
            counts = self.counts.get(context, {})
            count = counts.get(symbol, 0)
            total = sum(counts.values())
            score += math.log((count + self.alpha) / (total + self.alpha * self.vocab_size))
            if char == " ":
                score += word_boundary_bonus
            if self.order > 1:
                context = (context + (symbol,))[-(self.order - 1):]
        return context, score

    def end_score(self, state: tuple[str, ...]) -> float:
        counts = self.counts.get(state, {})
        count = counts.get(self.EOS, 0)
        total = sum(counts.values())
        return math.log((count + self.alpha) / (total + self.alpha * self.vocab_size))


def ctc_prefix_beam_search(
    log_probs,
    token_symbols: Sequence[str | None],
    blank_id: int,
    *,
    beam_width: int = 16,
    token_topk: int = 24,
    lm: CharacterNGramLM | None = None,
    lm_weight: float = 0.0,
    word_boundary_bonus: float = 0.0,
) -> dict:
    """Decode one [time, class] CTC log-probability matrix.

    token_symbols has one item per class; the blank class must map to None.
    lm_weight=0 gives acoustic-only prefix beam search.
    """
    if hasattr(log_probs, "detach"):
        values = log_probs.detach().float().cpu().tolist()
    elif hasattr(log_probs, "tolist"):
        values = log_probs.tolist()
    else:
        values = [list(frame) for frame in log_probs]
    if not isinstance(values, list) or not values or not isinstance(values[0], (list, tuple)):
        raise ValueError("log_probs must have shape [time, classes]")
    class_count = len(token_symbols)
    if any(len(frame) != class_count for frame in values):
        raise ValueError("every log_probs frame must have the CTC class count")
    if not 0 <= blank_id < class_count:
        raise ValueError("blank_id is outside the CTC class range")
    if token_symbols[blank_id] is not None:
        raise ValueError("the blank token symbol must be None")
    if beam_width < 1 or token_topk < 1:
        raise ValueError("beam_width and token_topk must be >= 1")
    if not any(math.isfinite(float(value)) for frame in values for value in frame):
        raise ValueError("log_probs contains no finite values")
    if any(math.isnan(float(value)) or float(value) == math.inf for frame in values for value in frame):
        raise ValueError("log_probs cannot contain NaN or positive infinity")

    # Entry layout: [probability_ending_blank, probability_ending_nonblank,
    #                cumulative_LM_log_score, LM_state].
    initial_state = lm._bos_state if lm is not None else ()
    beams: dict[tuple[int, ...], list] = {(): [0.0, -math.inf, 0.0, initial_state]}

    def update(target, slot, contribution, lm_score, lm_state):
        entry = next_beams.get(target)
        if entry is None:
            entry = [-math.inf, -math.inf, lm_score, lm_state]
            next_beams[target] = entry
        entry[slot] = _logadd(entry[slot], contribution)

    for frame in values:
        k = min(int(token_topk), len(frame))
        candidates = sorted(range(len(frame)), key=lambda item: float(frame[item]), reverse=True)[:k]
        if blank_id not in candidates:
            candidates.append(blank_id)

        next_beams: dict[tuple[int, ...], list] = {}
        for prefix, entry in beams.items():
            p_blank, p_nonblank, lm_score, lm_state = entry
            total = _logadd(p_blank, p_nonblank)
            update(prefix, 0, total + float(frame[blank_id]), lm_score, lm_state)

            for token_id in candidates:
                if token_id == blank_id:
                    continue
                acoustic = float(frame[token_id])
                if acoustic == -math.inf:
                    continue
                symbol = token_symbols[token_id]
                if symbol is None:
                    continue

                if prefix and token_id == prefix[-1]:
                    # Repeating a label without an intervening blank does not
                    # append a new character after CTC collapse.
                    update(prefix, 1, p_nonblank + acoustic, lm_score, lm_state)
                    source_score = p_blank + acoustic
                else:
                    source_score = total + acoustic

                child = prefix + (token_id,)
                if lm is None:
                    child_state, child_lm_score = (), lm_score
                else:
                    child_state, delta = lm.advance(lm_state, symbol, word_boundary_bonus)
                    child_lm_score = lm_score + delta
                update(child, 1, source_score, child_lm_score, child_state)

        def rank(item):
            _, state = item
            acoustic = _logadd(state[0], state[1])
            end_bonus = lm.end_score(state[3]) if lm is not None else 0.0
            return acoustic + lm_weight * (state[2] + end_bonus)

        beams = dict(sorted(next_beams.items(), key=rank, reverse=True)[:beam_width])
        if not beams:
            raise RuntimeError("CTC beam search produced no surviving prefixes")

    def final_rank(item):
        _, state = item
        acoustic = _logadd(state[0], state[1])
        end_bonus = lm.end_score(state[3]) if lm is not None else 0.0
        return acoustic + lm_weight * (state[2] + end_bonus)

    best_prefix, best_state = max(beams.items(), key=final_rank)
    text = "".join(str(token_symbols[token_id]).replace("▁", " ") for token_id in best_prefix)
    return {
        "text": text,
        "token_ids": list(best_prefix),
        "acoustic_logprob": _logadd(best_state[0], best_state[1]),
        "lm_logprob": best_state[2] + (lm.end_score(best_state[3]) if lm is not None else 0.0),
        "combined_score": final_rank((best_prefix, best_state)),
        "beam_width": int(beam_width),
        "lm_weight": float(lm_weight),
    }
