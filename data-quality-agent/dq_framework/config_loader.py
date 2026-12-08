from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import yaml

RULE_TYPES = {"not_null", "regex", "range", "allowed_values", "unique"}
SEVERITIES = {"error", "warn"}


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Rule:
    type: str
    name: str
    severity: str = "error"
    column: Optional[str] = None
    columns: tuple = ()
    pattern: Optional[str] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    values: tuple = ()


@dataclass(frozen=True)
class GateConfig:
    max_failure_rate: float = 1.0
    abort_on_breach: bool = False


@dataclass(frozen=True)
class DQConfig:
    table: str
    layer: str
    rules: tuple
    gate: GateConfig = field(default_factory=GateConfig)


def load_config(path: str) -> DQConfig:
    with open(Path(path), "r", encoding="utf-8") as f:
        return parse_config(yaml.safe_load(f))


def parse_config(raw: dict[str, Any]) -> DQConfig:
    if not isinstance(raw, dict):
        raise ConfigError("Config must be a mapping")
    for key in ("table", "layer", "rules"):
        if key not in raw:
            raise ConfigError(f"Missing required key: {key}")

    rules = tuple(_parse_rule(r) for r in raw["rules"])
    names = [r.name for r in rules]
    duplicates = {n for n in names if names.count(n) > 1}
    if duplicates:
        raise ConfigError(f"Duplicate rule names: {sorted(duplicates)}")

    return DQConfig(
        table=raw["table"],
        layer=raw["layer"],
        rules=rules,
        gate=_parse_gate(raw.get("gate") or {}),
    )


def _parse_rule(raw: dict[str, Any]) -> Rule:
    rule_type = raw.get("type")
    if rule_type not in RULE_TYPES:
        raise ConfigError(f"Unknown rule type: {rule_type!r}")

    severity = raw.get("severity", "error")
    if severity not in SEVERITIES:
        raise ConfigError(f"Invalid severity {severity!r} (use error or warn)")

    if rule_type == "unique":
        columns = tuple(raw.get("columns") or ())
        if not columns:
            raise ConfigError("unique rule requires 'columns'")
        default_name = "unique_" + "_".join(columns)
        return Rule(type=rule_type, name=raw.get("name", default_name),
                    severity=severity, columns=columns)

    column = raw.get("column")
    if not column:
        raise ConfigError(f"{rule_type} rule requires 'column'")

    rule = dict(type=rule_type, name=raw.get("name", f"{rule_type}_{column}"),
                severity=severity, column=column)

    if rule_type == "regex":
        if not raw.get("pattern"):
            raise ConfigError("regex rule requires 'pattern'")
        rule["pattern"] = raw["pattern"]
    elif rule_type == "range":
        if raw.get("min") is None and raw.get("max") is None:
            raise ConfigError("range rule requires 'min' and/or 'max'")
        rule["min_value"] = raw.get("min")
        rule["max_value"] = raw.get("max")
    elif rule_type == "allowed_values":
        if not raw.get("values"):
            raise ConfigError("allowed_values rule requires 'values'")
        rule["values"] = tuple(str(v) for v in raw["values"])

    return Rule(**rule)


def _parse_gate(raw: dict[str, Any]) -> GateConfig:
    rate = raw.get("max_failure_rate", 1.0)
    if not 0 <= rate <= 1:
        raise ConfigError("max_failure_rate must be between 0 and 1")
    return GateConfig(max_failure_rate=rate,
                      abort_on_breach=bool(raw.get("abort_on_breach", False)))
