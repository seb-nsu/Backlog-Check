"""BC-20: a description or criterion still holds an open question ("?", "klären", "tbc")."""

from __future__ import annotations

import re
from collections.abc import Iterator

from ..context import Context, text_fields
from ..model import Finding

RULE = "BC-20"


def check_bc20(ctx: Context) -> Iterator[Finding]:
    languages = ctx.config.languages()
    patterns = [
        re.compile(p, re.IGNORECASE)
        for lang in languages
        for p in ctx.config.open_question_patterns[lang]
    ]
    # Same flags as BC-16, so that both rules agree on what a placeholder is.
    placeholders = [
        re.compile(p) for lang in languages for p in ctx.config.placeholder_patterns[lang]
    ]
    for item in ctx.active:
        # ASSUMPTION: only description and criteria are checked, as the rule says; a title
        # phrased as a question is common and names the topic, not an open point.
        for text_field in text_fields(item)[1:]:
            text = text_field.text
            covered = [m.span() for p in placeholders for m in p.finditer(text)]
            # ASSUMPTION: a match that ends inside a BC-16 placeholder ("???", "<zu klären>")
            # belongs to BC-16 and is not reported twice, whether or not BC-16 runs.
            matches = [
                m
                for p in patterns
                for m in p.finditer(text)
                if not any(start < m.end() <= end for start, end in covered)
            ]
            if not matches:
                continue
            first = min(matches, key=lambda m: (m.start(), -m.end()))
            yield ctx.finding(
                RULE,
                item,
                "bc20.open_question",
                params={"text": first.group()},
                field=text_field.name,
                span=first.span(),
            )
