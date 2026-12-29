"""BC-19: no acceptance criterion of a story names an error, an empty input or a limit."""

from __future__ import annotations

import re
from collections.abc import Iterator

from ..context import Context
from ..model import Finding

RULE = "BC-19"


def check_bc19(ctx: Context) -> Iterator[Finding]:
    patterns = [
        re.compile(p, re.IGNORECASE)
        for lang in ctx.config.languages()
        for p in ctx.config.edge_case_patterns[lang]
    ]
    for item in ctx.active:
        # ASSUMPTION: only stories with at least one criterion are checked. Without criteria
        # BC-01 reports already; a bug is itself the error case; epics need no criteria.
        if item.kind != "story" or not item.acceptance_criteria:
            continue
        if not any(p.search(text) for text in item.acceptance_criteria for p in patterns):
            yield ctx.finding(
                RULE,
                item,
                "bc19.happy_path_only",
                params={"count": len(item.acceptance_criteria)},
                field="acceptance_criteria",
            )
