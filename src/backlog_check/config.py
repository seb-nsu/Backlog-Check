"""Configuration with defaults. Every threshold and word list of the rules lives here."""

from __future__ import annotations

import datetime
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from .errors import ConfigError
from .model import KINDS, RULE_IDS, SEVERITIES, Finding

LANGUAGES = ("de", "en")
LANGUAGE_SETTINGS = ("de", "en", "auto")

DEFAULT_SEVERITY: dict[str, str] = {
    "BC-01": "error",
    "BC-02": "warning",
    "BC-03": "warning",
    "BC-04": "info",
    "BC-05": "info",
    "BC-06": "warning",
    "BC-07": "warning",
    "BC-08": "warning",
    "BC-09": "error",
    "BC-10": "info",
    "BC-11": "info",
    "BC-12": "info",
    "BC-13": "info",
    "BC-14": "warning",
    "BC-15": "info",
    "BC-16": "warning",
    "BC-17": "warning",
    "BC-18": "info",
    "BC-19": "info",
    "BC-20": "warning",
}

# Text heuristics of BC-10 and BC-11 may not be raised above warning (KONZEPT.md).
MAX_SEVERITY: dict[str, str] = {"BC-10": "warning", "BC-11": "warning"}

DEFAULT_VAGUE_WORDS: dict[str, list[str]] = {
    "de": ["schnell", "einfach", "benutzerfreundlich", "möglichst", "etc.", "fast"],
    "en": ["fast", "easy", "user-friendly", "etc."],
}

# Regular expressions, matched case-insensitively against title and description.
DEFAULT_BENEFIT_PATTERNS: dict[str, list[str]] = {
    "de": [r"\bdamit\b", r"\bum\b[^.!?\n]*?\bzu\b"],
    "en": [r"\bso that\b", r"\bin order to\b"],
}

DEFAULT_CONJUNCTIONS: dict[str, list[str]] = {"de": ["und"], "en": ["and"]}

# BC-04: the word right after a conjunction must fully match one of these regular expressions
# for the conjunction to join two activities. German verbs in user stories are lower-case
# infinitives; English verbs come from a list of common backlog verbs.
DEFAULT_ACTIVITY_PATTERNS: dict[str, list[str]] = {
    "de": [r"[a-zäöüß]+(?:en|ern|eln)"],
    "en": [
        r"(?i:add|approve|archive|assign|book|borrow|calculate|cancel|change|check|close|"
        r"configure|connect|copy|create|delete|display|download|edit|enter|export|filter|"
        r"generate|import|invite|list|load|log|manage|merge|move|notify|open|pay|print|"
        r"publish|read|register|reject|remove|renew|reserve|reset|restore|return|review|save|"
        r"schedule|search|select|send|share|show|sign|sort|split|submit|sync|track|update|"
        r"upload|validate|verify|view|write)(?:s|es|ed|d|ing)?"
    ],
}

# Unit spelling -> canonical unit. Used by BC-02 (unit present?) and BC-11 (same unit?).
DEFAULT_UNITS: dict[str, dict[str, str]] = {
    "de": {
        "ms": "ms",
        "millisekunde": "ms",
        "millisekunden": "ms",
        "s": "s",
        "sek": "s",
        "sekunde": "s",
        "sekunden": "s",
        "min": "min",
        "minute": "min",
        "minuten": "min",
        "h": "h",
        "std": "h",
        "stunde": "h",
        "stunden": "h",
        "tag": "d",
        "tage": "d",
        "tagen": "d",
        "werktag": "workday",
        "werktage": "workday",
        "werktagen": "workday",
        "woche": "week",
        "wochen": "week",
        "monat": "month",
        "monate": "month",
        "monaten": "month",
        "jahr": "year",
        "jahre": "year",
        "jahren": "year",
        "%": "%",
        "prozent": "%",
        "kb": "kb",
        "mb": "mb",
        "gb": "gb",
        "tb": "tb",
        "px": "px",
        "€": "eur",
        "eur": "eur",
        "euro": "eur",
        "klick": "click",
        "klicks": "click",
        "zeichen": "char",
        "einträge": "entry",
        "einträgen": "entry",
    },
    "en": {
        "ms": "ms",
        "millisecond": "ms",
        "milliseconds": "ms",
        "s": "s",
        "sec": "s",
        "second": "s",
        "seconds": "s",
        "min": "min",
        "minute": "min",
        "minutes": "min",
        "h": "h",
        "hr": "h",
        "hour": "h",
        "hours": "h",
        "day": "d",
        "days": "d",
        "week": "week",
        "weeks": "week",
        "month": "month",
        "months": "month",
        "year": "year",
        "years": "year",
        "%": "%",
        "percent": "%",
        "kb": "kb",
        "mb": "mb",
        "gb": "gb",
        "tb": "tb",
        "px": "px",
        "€": "eur",
        "eur": "eur",
        "euro": "eur",
        "euros": "eur",
        "click": "click",
        "clicks": "click",
        "character": "char",
        "characters": "char",
        "entries": "entry",
    },
}

# BC-11 compares quantities in a base unit: canonical unit -> (base unit, factor).
DEFAULT_UNIT_CONVERSIONS: dict[str, tuple[str, float]] = {
    "ms": ("s", 0.001),
    "min": ("s", 60),
    "h": ("s", 3600),
    "d": ("s", 86400),
    "week": ("s", 604800),
    "kb": ("byte", 1000),
    "mb": ("byte", 1000**2),
    "gb": ("byte", 1000**3),
    "tb": ("byte", 1000**4),
}

# Words skipped when BC-11 looks for the term in front of a number.
DEFAULT_TERM_STOPWORDS: dict[str, list[str]] = {
    "de": [
        "ab", "auf", "beträgt", "betragen", "bis", "binnen", "ca", "das", "dem", "den", "der",
        "des", "die", "ein", "eine", "einer", "etwa", "für", "höchstens", "im", "in",
        "innerhalb", "ist", "liegt", "max", "maximal", "mindestens", "mit", "nach", "sind",
        "spätestens", "über", "um", "unter", "vom", "von", "zu",
        "dauert", "erfolgt", "gilt", "gelten", "hat", "haben", "kommt", "kommen", "läuft",
        "wird", "werden",
    ],
    "en": [
        "a", "about", "after", "an", "approximately", "are", "at", "by", "for", "in", "is",
        "least", "less", "max", "maximum", "minimum", "more", "most", "of", "over", "than",
        "the", "to", "under", "up", "within",
        "arrives", "be", "comes", "has", "have", "is", "lasts", "runs", "takes", "will",
    ],
}  # fmt: skip

# Words left out when BC-10 compares titles and descriptions: articles, conjunctions and the
# fixed phrases of a user story.
DEFAULT_SIMILARITY_STOPWORDS: dict[str, list[str]] = {
    "de": [
        "als", "am", "an", "auf", "aus", "bei", "damit", "das", "dem", "den", "der", "des",
        "die", "ein", "eine", "einem", "einen", "einer", "es", "für", "ich", "im", "in", "ist",
        "kann", "können", "mit", "möchte", "oder", "sind", "um", "und", "von", "werden",
        "wird", "zu", "zum", "zur",
    ],
    "en": [
        "a", "an", "and", "as", "at", "be", "by", "can", "for", "from", "i", "in", "is", "it",
        "of", "on", "or", "so", "that", "the", "to", "want", "with",
    ],
}  # fmt: skip

# BC-14: a bug description that matches none of these has no steps to reproduce.
DEFAULT_REPRO_PATTERNS: dict[str, list[str]] = {
    "de": [r"\bschritte?\b", r"reproduz", r"nachstell", r"(?m)^\s*1[.)]\s"],
    "en": [r"\bsteps?\b", r"\brepro", r"(?m)^\s*1[.)]\s"],
}

# BC-16: placeholders left in the text, matched case-sensitively. Angle brackets count only
# when no space follows "<" or precedes ">", so comparisons like "< 2 s" do not match.
DEFAULT_PLACEHOLDER_PATTERNS: dict[str, list[str]] = {
    "de": [r"<[^\s<>](?:[^<>\n]{0,78}[^\s<>])?>", r"\bTODO\b", r"\bTBD\b", r"\bFIXME\b",
           r"\bXXX\b", r"\?{3,}"],
    "en": [r"<[^\s<>](?:[^<>\n]{0,78}[^\s<>])?>", r"\bTODO\b", r"\bTBD\b", r"\bFIXME\b",
           r"\bXXX\b", r"\?{3,}"],
}  # fmt: skip

# BC-19: a criterion that matches one of these (case-insensitively) names an error, an empty
# input or a limit. A plain negation ("nicht", "not") does not count.
DEFAULT_EDGE_CASE_PATTERNS: dict[str, list[str]] = {
    "de": [
        r"fehler(?!frei)", r"\bungültig", r"\bfalsch", r"\bleer", r"\bfehl(?:t|en|end)",
        r"\bscheiter", r"\babgelehnt", r"\babbruch|\babbrechen|\bbricht\b[^.!?\n]*\bab\b",
        r"grenz", r"\bhöchstens\b", r"\bmindestens\b", r"\bmaximal", r"\bminimal",
        r"\b(?:mehr|weniger|kleiner|größer) als\b", r"\bbis zu\b", r"überschreit|unterschreit",
        r"\btimeout", r"\bnicht erreichbar\b", r"[<>≤≥]\s*\d",
    ],
    "en": [
        r"\berror", r"\bfail", r"\binvalid\b", r"\bwrong\b", r"\bempty\b", r"\bmissing\b",
        r"\breject", r"\bden(?:y|ied)\b", r"\blimit", r"\bat (?:most|least)\b", r"\bup to\b",
        r"\bmaximum\b", r"\bminimum\b", r"\b(?:more|less|fewer|smaller|larger|greater) than\b",
        r"\bexceed", r"\btime(?:s)?[ -]?out\b", r"\bunavailable\b|\bunreachable\b",
        r"[<>≤≥]\s*\d",
    ],
}  # fmt: skip

# BC-20: open questions in a description or criterion, matched case-insensitively. The first
# pattern is a last sentence that ends the field with a question mark.
DEFAULT_OPEN_QUESTION_PATTERNS: dict[str, list[str]] = {
    "de": [r"[^\s.!?][^.!?\n]*\?+(?=\s*\Z)", r"\b(?:ab(?:zu)?)?klären\b", r"\btbc\b"],
    "en": [r"[^\s.!?][^.!?\n]*\?+(?=\s*\Z)", r"\btbc\b", r"\bto be clarified\b"],
}

# Suggestions for BC-02: vague word (case-folded) -> measurable wording to replace it with.
# Placeholders in angle brackets are left for the author to fill in.
DEFAULT_MEASURABLE_HINTS: dict[str, dict[str, str]] = {
    "de": {
        "schnell": "in höchstens <n> Sekunden",
        "einfach": "mit höchstens <n> Klicks",
        "benutzerfreundlich": "<n> von <m> Testpersonen schaffen es ohne Hilfe",
        "möglichst": "mindestens <n> %",
        "etc.": "eine vollständige Liste der Fälle",
        "fast": "zu mindestens <n> %",
    },
    "en": {
        "fast": "within <n> seconds",
        "easy": "in at most <n> clicks",
        "user-friendly": "<n> of <m> test users succeed without help",
        "etc.": "a complete list of the cases",
    },
}

DEFAULT_DONE_STATUSES = ("done", "closed", "erledigt", "abgeschlossen")


IGNORE_KEYS = {"rule", "item", "field", "related"}

# Custom rules: ids like "TEAM-01"; the prefix "BC-" is reserved for the built-in rules.
CUSTOM_RULE_ID = re.compile(r"[A-Za-z][A-Za-z0-9_]*-\d+")
CUSTOM_RULE_KEYS = {
    "id", "pattern", "mode", "fields", "kinds", "severity", "enabled", "title", "message",
    "suggestion",
}  # fmt: skip
CUSTOM_MODES = ("forbid", "require")
CUSTOM_FIELDS = ("title", "description", "acceptance_criteria")


@dataclass(frozen=True)
class IgnoreEntry:
    """A deliberately accepted finding. ``field`` and ``related`` narrow it to one finding."""

    rule: str
    item: str
    field: str | None = None
    related: str | None = None

    def matches(self, finding: Finding) -> bool:
        return (
            finding.rule == self.rule
            and finding.item == self.item
            and (self.field is None or finding.field == self.field)
            and (self.related is None or self.related in finding.related)
        )


@dataclass(frozen=True)
class CustomRule:
    """A rule defined in the configuration: a regular expression that must not (``forbid``)
    or must (``require``) match in the given fields. Its texts come from the configuration
    and are looked up like catalog entries under ``rule.<id>``, ``custom.<id>`` and
    ``custom.<id>.fix``."""

    id: str
    pattern: str
    title: Mapping[str, str]
    message: Mapping[str, str]
    mode: str = "forbid"
    fields: tuple[str, ...] = CUSTOM_FIELDS
    kinds: tuple[str, ...] = KINDS
    severity: str = "warning"
    enabled: bool = True
    suggestion: Mapping[str, str] | None = None

    @property
    def message_key(self) -> str:
        return f"custom.{self.id}"

    @property
    def suggestion_key(self) -> str:
        return f"custom.{self.id}.fix"


@dataclass(frozen=True)
class RuleSettings:
    enabled: bool
    severity: str


@dataclass(frozen=True)
class Config:
    """Validated configuration. Build it with :meth:`from_dict`; unset values use defaults."""

    language: str = "de"
    rules: Mapping[str, RuleSettings] = field(
        default_factory=lambda: {r: RuleSettings(True, DEFAULT_SEVERITY[r]) for r in RULE_IDS}
    )
    max_estimate: float = 13
    max_criteria: int = 8
    estimate_required_top: int = 20
    duplicate_threshold: float = 0.8
    done_statuses: tuple[str, ...] = DEFAULT_DONE_STATUSES
    vague_words: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_VAGUE_WORDS)
    )
    benefit_patterns: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_BENEFIT_PATTERNS)
    )
    conjunctions: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_CONJUNCTIONS)
    )
    activity_patterns: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_ACTIVITY_PATTERNS)
    )
    units: Mapping[str, Mapping[str, str]] = field(
        default_factory=lambda: {lang: dict(units) for lang, units in DEFAULT_UNITS.items()}
    )
    unit_conversions: Mapping[str, tuple[str, float]] = field(
        default_factory=lambda: dict(DEFAULT_UNIT_CONVERSIONS)
    )
    term_stopwords: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_TERM_STOPWORDS)
    )
    similarity_stopwords: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_SIMILARITY_STOPWORDS)
    )
    repro_patterns: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_REPRO_PATTERNS)
    )
    placeholder_patterns: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_PLACEHOLDER_PATTERNS)
    )
    edge_case_patterns: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_EDGE_CASE_PATTERNS)
    )
    open_question_patterns: Mapping[str, tuple[str, ...]] = field(
        default_factory=lambda: _freeze_lists(DEFAULT_OPEN_QUESTION_PATTERNS)
    )
    measurable_hints: Mapping[str, Mapping[str, str]] = field(
        default_factory=lambda: {lang: dict(h) for lang, h in DEFAULT_MEASURABLE_HINTS.items()}
    )
    reference_date: str | None = None
    stale_days: int = 180
    epic_goal_min_words: int = 5
    ignore: tuple[IgnoreEntry, ...] = ()
    list_separator: str | None = None
    custom_rules: tuple[CustomRule, ...] = ()

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None = None) -> Config:
        """Build a configuration from a JSON-like mapping, validating every value."""
        if data is None:
            data = {}
        if not isinstance(data, Mapping):
            raise ConfigError("config.not_an_object")
        unknown = sorted(set(data) - set(_PARSERS))
        if unknown:
            raise ConfigError("config.unknown_key", {"key": unknown[0]})
        values = {key: _PARSERS[key](data[key]) for key in sorted(data)}
        custom_ids = {rule.id for rule in values.get("custom_rules", ())}
        for entry in values.get("ignore", ()):
            if entry.rule not in RULE_IDS and entry.rule not in custom_ids:
                raise _invalid("ignore", [entry.rule, entry.item])
        return cls(**values)

    def rule_ids(self) -> tuple[str, ...]:
        """The built-in rule ids followed by the ids of the custom rules."""
        return RULE_IDS + tuple(rule.id for rule in self.custom_rules)

    def texts(self, language: str) -> dict[str, str]:
        """Catalog entries of the custom rules in ``language``.

        A text given only in the other language is used for both.
        """
        texts = {}
        for rule in self.custom_rules:
            texts[f"rule.{rule.id}"] = _in_language(rule.title, language)
            texts[rule.message_key] = _in_language(rule.message, language)
            if rule.suggestion is not None:
                texts[rule.suggestion_key] = _in_language(rule.suggestion, language)
        return texts

    def languages(self) -> tuple[str, ...]:
        """Languages whose word lists and patterns apply."""
        return LANGUAGES if self.language == "auto" else (self.language,)

    def is_done(self, status: str | None) -> bool:
        return status is not None and status.strip().casefold() in {
            s.casefold() for s in self.done_statuses
        }


def _in_language(texts: Mapping[str, str], language: str) -> str:
    # ASSUMPTION: a custom text given in one language only is used for both languages.
    return texts.get(language) or next(texts[lang] for lang in LANGUAGES if lang in texts)


def _freeze_lists(data: Mapping[str, list[str]]) -> dict[str, tuple[str, ...]]:
    return {lang: tuple(words) for lang, words in data.items()}


def _invalid(key: str, value: Any) -> ConfigError:
    return ConfigError("config.invalid_value", {"key": key, "value": repr(value)})


def _number(key: str, minimum: float, integer: bool = False):
    def parse(value: Any) -> float:
        valid_type = int if integer else (int, float)
        if isinstance(value, bool) or not isinstance(value, valid_type) or value < minimum:
            raise _invalid(key, value)
        return value

    return parse


def _parse_language(value: Any) -> str:
    if value not in LANGUAGE_SETTINGS:
        raise _invalid("language", value)
    return value


def _parse_rules(value: Any) -> dict[str, RuleSettings]:
    if not isinstance(value, Mapping):
        raise _invalid("rules", value)
    result = {r: RuleSettings(True, DEFAULT_SEVERITY[r]) for r in RULE_IDS}
    for rule_id in sorted(value):
        settings = value[rule_id]
        if rule_id not in result:
            raise ConfigError("config.unknown_rule", {"rule": rule_id})
        if not isinstance(settings, Mapping) or set(settings) - {"enabled", "severity"}:
            raise _invalid(f"rules.{rule_id}", settings)
        enabled = settings.get("enabled", True)
        if not isinstance(enabled, bool):
            raise _invalid(f"rules.{rule_id}.enabled", enabled)
        severity = settings.get("severity", DEFAULT_SEVERITY[rule_id])
        if severity not in SEVERITIES:
            raise _invalid(f"rules.{rule_id}.severity", severity)
        limit = MAX_SEVERITY.get(rule_id)
        if limit and SEVERITIES.index(severity) > SEVERITIES.index(limit):
            raise ConfigError(
                "config.severity_too_high", {"rule": rule_id, "severity": severity, "max": limit}
            )
        result[rule_id] = RuleSettings(enabled, severity)
    return result


def _string_list(key: str, value: Any) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(v, str) and v for v in value):
        raise _invalid(key, value)
    return tuple(value)


def _per_language(key: str, defaults: Mapping[str, list[str]], check_regex: bool = False):
    def parse(value: Any) -> dict[str, tuple[str, ...]]:
        if not isinstance(value, Mapping) or set(value) - set(LANGUAGES):
            raise _invalid(key, value)
        # ASSUMPTION: a list given for a language replaces the default list of that
        # language; languages not given keep their defaults.
        result = _freeze_lists(defaults)
        for lang in sorted(value):
            result[lang] = _string_list(f"{key}.{lang}", value[lang])
            if check_regex:
                for pattern in result[lang]:
                    try:
                        re.compile(pattern)
                    except re.error:
                        raise _invalid(f"{key}.{lang}", pattern) from None
        return result

    return parse


def _word_table(key: str, defaults: Mapping[str, Mapping[str, str]]):
    def parse(value: Any) -> dict[str, dict[str, str]]:
        if not isinstance(value, Mapping) or set(value) - set(LANGUAGES):
            raise _invalid(key, value)
        result = {lang: dict(table) for lang, table in defaults.items()}
        for lang in sorted(value):
            table = value[lang]
            if not isinstance(table, Mapping) or not all(
                isinstance(k, str) and k and isinstance(v, str) and v for k, v in table.items()
            ):
                raise _invalid(f"{key}.{lang}", table)
            result[lang] = {k.casefold(): v for k, v in table.items()}
        return result

    return parse


_parse_units = _word_table("units", DEFAULT_UNITS)


def _parse_unit_conversions(value: Any) -> dict[str, tuple[str, float]]:
    # ASSUMPTION: a given table replaces the default table as a whole.
    if not isinstance(value, Mapping):
        raise _invalid("unit_conversions", value)
    result = {}
    for unit in sorted(value):
        entry = value[unit]
        if not (
            isinstance(entry, list)
            and len(entry) == 2
            and isinstance(entry[0], str)
            and entry[0]
            and isinstance(entry[1], int | float)
            and not isinstance(entry[1], bool)
            and entry[1] > 0
        ):
            raise _invalid(f"unit_conversions.{unit}", entry)
        result[unit] = (entry[0], entry[1])
    return result


def _parse_ignore(value: Any) -> tuple[IgnoreEntry, ...]:
    if not isinstance(value, list):
        raise _invalid("ignore", value)
    result = []
    for entry in value:
        if isinstance(entry, Mapping) and {"rule", "item"} <= set(entry) <= IGNORE_KEYS:
            parts = dict(entry)
        elif isinstance(entry, list) and len(entry) == 2:
            parts = {"rule": entry[0], "item": entry[1]}
        else:
            raise _invalid("ignore", entry)
        optional = [parts.get("field"), parts.get("related")]
        if (
            not isinstance(parts["rule"], str)
            or not isinstance(parts["item"], str)
            or not all(v is None or isinstance(v, str) for v in optional)
        ):
            raise _invalid("ignore", entry)
        result.append(IgnoreEntry(**parts))
    return tuple(result)


def _parse_custom_rules(value: Any) -> tuple[CustomRule, ...]:
    if not isinstance(value, list):
        raise _invalid("custom_rules", value)
    rules: list[CustomRule] = []
    for index, entry in enumerate(value):
        key = f"custom_rules[{index}]"
        if not isinstance(entry, Mapping) or not {"id", "pattern", "title", "message"} <= set(
            entry
        ):
            raise _invalid(key, entry)
        unknown = sorted(set(entry) - CUSTOM_RULE_KEYS)
        if unknown:
            raise ConfigError("config.unknown_key", {"key": f"{key}.{unknown[0]}"})
        rule_id = entry["id"]
        if (
            not isinstance(rule_id, str)
            or not CUSTOM_RULE_ID.fullmatch(rule_id)
            or rule_id.upper().startswith("BC-")
            or rule_id in {rule.id for rule in rules}
        ):
            raise _invalid(f"{key}.id", rule_id)
        pattern = entry["pattern"]
        try:
            if not isinstance(pattern, str) or not pattern or re.compile(pattern).match(""):
                raise _invalid(f"{key}.pattern", pattern)
        except re.error:
            raise _invalid(f"{key}.pattern", pattern) from None
        mode = entry.get("mode", "forbid")
        if mode not in CUSTOM_MODES:
            raise _invalid(f"{key}.mode", mode)
        fields = _choice_list(
            f"{key}.fields", entry.get("fields", list(CUSTOM_FIELDS)), CUSTOM_FIELDS
        )
        kinds = _choice_list(f"{key}.kinds", entry.get("kinds", list(KINDS)), KINDS)
        severity = entry.get("severity", "warning")
        if severity not in SEVERITIES:
            raise _invalid(f"{key}.severity", severity)
        enabled = entry.get("enabled", True)
        if not isinstance(enabled, bool):
            raise _invalid(f"{key}.enabled", enabled)
        # The message may use {text} (the matched text) in mode forbid; require has no match.
        params = {"text": ""} if mode == "forbid" else {}
        title = _custom_texts(f"{key}.title", entry["title"], {})
        message = _custom_texts(f"{key}.message", entry["message"], params)
        suggestion = None
        if "suggestion" in entry:
            suggestion = _custom_texts(f"{key}.suggestion", entry["suggestion"], params)
        rules.append(
            CustomRule(
                rule_id, pattern, title, message, mode, fields, kinds, severity, enabled, suggestion
            )
        )
    return tuple(rules)


def _choice_list(key: str, value: Any, choices: tuple[str, ...]) -> tuple[str, ...]:
    if not isinstance(value, list) or not value or not all(v in choices for v in value):
        raise _invalid(key, value)
    # Keep the canonical order so that findings do not depend on the order in the file.
    return tuple(choice for choice in choices if choice in value)


def _custom_texts(key: str, value: Any, params: Mapping[str, str]) -> dict[str, str]:
    if (
        not isinstance(value, Mapping)
        or not value
        or set(value) - set(LANGUAGES)
        or not all(isinstance(text, str) and text for text in value.values())
    ):
        raise _invalid(key, value)
    for lang in sorted(value):
        try:
            value[lang].format(**params)
        except (KeyError, IndexError, ValueError, AttributeError):
            raise _invalid(f"{key}.{lang}", value[lang]) from None
    return {lang: value[lang] for lang in LANGUAGES if lang in value}


def _parse_reference_date(value: Any) -> str | None:
    # No clock is read: BC-13 only runs when the caller states the reference date.
    if value is None:
        return None
    try:
        return datetime.date.fromisoformat(value).isoformat()
    except (TypeError, ValueError):
        raise _invalid("reference_date", value) from None


def _parse_separator(value: Any) -> str | None:
    if value is not None and not (isinstance(value, str) and value):
        raise _invalid("list_separator", value)
    return value


_PARSERS = {
    "language": _parse_language,
    "rules": _parse_rules,
    "max_estimate": _number("max_estimate", 0),
    "max_criteria": _number("max_criteria", 0, integer=True),
    "estimate_required_top": _number("estimate_required_top", 0, integer=True),
    "duplicate_threshold": _number("duplicate_threshold", 0),
    "done_statuses": lambda v: _string_list("done_statuses", v),
    "vague_words": _per_language("vague_words", DEFAULT_VAGUE_WORDS),
    "benefit_patterns": _per_language("benefit_patterns", DEFAULT_BENEFIT_PATTERNS, True),
    "conjunctions": _per_language("conjunctions", DEFAULT_CONJUNCTIONS),
    "activity_patterns": _per_language("activity_patterns", DEFAULT_ACTIVITY_PATTERNS, True),
    "units": _parse_units,
    "unit_conversions": _parse_unit_conversions,
    "term_stopwords": _per_language("term_stopwords", DEFAULT_TERM_STOPWORDS),
    "similarity_stopwords": _per_language("similarity_stopwords", DEFAULT_SIMILARITY_STOPWORDS),
    "repro_patterns": _per_language("repro_patterns", DEFAULT_REPRO_PATTERNS, True),
    "placeholder_patterns": _per_language(
        "placeholder_patterns", DEFAULT_PLACEHOLDER_PATTERNS, True
    ),
    "edge_case_patterns": _per_language("edge_case_patterns", DEFAULT_EDGE_CASE_PATTERNS, True),
    "open_question_patterns": _per_language(
        "open_question_patterns", DEFAULT_OPEN_QUESTION_PATTERNS, True
    ),
    "measurable_hints": _word_table("measurable_hints", DEFAULT_MEASURABLE_HINTS),
    "reference_date": _parse_reference_date,
    "stale_days": _number("stale_days", 0, integer=True),
    "epic_goal_min_words": _number("epic_goal_min_words", 0, integer=True),
    "ignore": _parse_ignore,
    "list_separator": _parse_separator,
    "custom_rules": _parse_custom_rules,
}
