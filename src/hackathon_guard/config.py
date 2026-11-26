"""Configuration loading (TOML presets + CLI overrides)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

try:  # pragma: no cover
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover
    try:
        import tomli as tomllib  # type: ignore
    except ModuleNotFoundError:  # pragma: no cover
        tomllib = None  # type: ignore


@dataclass
class Config:
    required_files: List[str] = field(default_factory=list)
    dev_tool_files: List[str] = field(default_factory=list)
    workspace_markers: List[str] = field(default_factory=list)
    placeholders: List[str] = field(default_factory=list)
    template_markers: List[str] = field(default_factory=list)
    secret_markers: List[str] = field(default_factory=list)
    junk_extensions: List[str] = field(default_factory=list)
    junk_names: List[str] = field(default_factory=list)
    max_file_mb: float = 50.0
    max_pkg_mb: float = 300.0
    expect_rows: Optional[int] = None
    expect_sha256: Optional[str] = None
    csv_value_min: float = 0.0
    csv_value_max: float = 100.0
    readme_required_keywords: List[str] = field(default_factory=list)
    entry_scripts: List[str] = field(default_factory=list)
    forbidden_strings: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        return cls(
            required_files=list(data.get("required_files", [])),
            dev_tool_files=list(data.get("dev_tool_files", [])),
            workspace_markers=list(data.get("workspace_markers", [])),
            placeholders=list(data.get("placeholders", [])),
            template_markers=list(data.get("template_markers", [])),
            secret_markers=list(data.get("secret_markers", [])),
            junk_extensions=list(data.get("junk_extensions", [])),
            junk_names=list(data.get("junk_names", [])),
            max_file_mb=float(data.get("max_file_mb", 50.0)),
            max_pkg_mb=float(data.get("max_pkg_mb", 300.0)),
            expect_rows=data.get("expect_rows"),
            expect_sha256=data.get("expect_sha256"),
            csv_value_min=float(data.get("csv_value_min", 0.0)),
            csv_value_max=float(data.get("csv_value_max", 100.0)),
            readme_required_keywords=list(data.get("readme_required_keywords", [])),
            entry_scripts=list(data.get("entry_scripts", [])),
            forbidden_strings=list(data.get("forbidden_strings", [])),
        )

    def merged_with(self, overrides: Dict[str, Any]) -> "Config":
        """Return a new Config with non-None override values applied."""
        base = self.__dict__.copy()
        for k, v in overrides.items():
            if v is not None and k in base:
                base[k] = v
        return Config(**base)


def load_preset(name: str, presets_dir: Optional[str] = None) -> Config:
    """Load a named preset TOML file into a Config."""
    if tomllib is None:  # pragma: no cover
        raise RuntimeError(
            "TOML 预设需要 Python 3.11+；Python 3.8-3.10 请安装 `pip install tomli`"
        )
    if presets_dir is None:
        presets_dir = os.path.join(os.path.dirname(__file__), "presets")
    path = os.path.join(presets_dir, name + ".toml")
    if not os.path.exists(path):
        raise FileNotFoundError("preset not found: %s" % name)
    with open(path, "rb") as f:
        data = tomllib.load(f)
    return Config.from_dict(data)


def list_presets(presets_dir: Optional[str] = None) -> List[str]:
    if presets_dir is None:
        presets_dir = os.path.join(os.path.dirname(__file__), "presets")
    if not os.path.isdir(presets_dir):
        return []
    return sorted(
        os.path.splitext(fn)[0]
        for fn in os.listdir(presets_dir)
        if fn.endswith(".toml")
    )

