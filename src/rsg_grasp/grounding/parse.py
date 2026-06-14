"""Parse a referring expression into a target noun phrase + relation constraints.

"the red cup to the left of the bowl"
    -> ParsedQuery(target="red cup",
                   constraints=[(LEFT, "bowl")])

P0 ships a lightweight rule-based parser (regex over a small relation lexicon) so
the pipeline runs with no LLM. In P2+ this can be swapped for an LLM parser behind
the same `ParsedQuery` interface; downstream `resolve()` does not care which produced it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from rsg_grasp.types import RelationType

# Surface forms -> relation type. Order matters: match longer phrases first.
_RELATION_LEXICON: list[tuple[str, RelationType]] = [
    (r"to the left of", RelationType.LEFT),
    (r"left of", RelationType.LEFT),
    (r"to the right of", RelationType.RIGHT),
    (r"right of", RelationType.RIGHT),
    (r"inside( of)?", RelationType.INSIDE),
    (r"in(side)? the", RelationType.INSIDE),
    (r"on top of", RelationType.ON),
    (r"on( the)?", RelationType.ON),
    (r"next to", RelationType.NEAR),
    (r"near", RelationType.NEAR),
    (r"beside", RelationType.NEAR),
]

_STOPWORDS = {"the", "a", "an", "please", "grasp", "pick", "up", "grab", "take"}


@dataclass
class ParsedQuery:
    target: str                                   # head noun phrase, e.g. "red cup"
    constraints: list[tuple[RelationType, str]] = field(default_factory=list)
    raw: str = ""


def _clean(phrase: str) -> str:
    words = [w for w in re.findall(r"[a-zA-Z]+", phrase.lower()) if w not in _STOPWORDS]
    return " ".join(words).strip()


def parse_instruction(text: str) -> ParsedQuery:
    """Split an instruction into target NP + a list of (relation, anchor) constraints."""
    s = text.lower().strip()

    # Find the first relation keyword; everything before is the target, after is the anchor.
    for pattern, rel in _RELATION_LEXICON:
        m = re.search(rf"\b{pattern}\b", s)
        if m:
            target = _clean(s[: m.start()])
            anchor = _clean(s[m.end():])
            # Allow chained anchors only minimally (P0): take the first anchor phrase.
            return ParsedQuery(target=target, constraints=[(rel, anchor)], raw=text)

    return ParsedQuery(target=_clean(s), constraints=[], raw=text)
