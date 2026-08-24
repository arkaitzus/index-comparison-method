"""Loading index data from CSV or Excel sources.

Supports the original workflow (Excel workbooks with one sheet per year,
a 'C_GEO' country-code index, and an optional 'weights' row) as well as
plain CSV files, so the sample dataset shipped with this repo doesn't
require Excel.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd
import yaml


def load_index_data(
    path: str | Path,
    sheet: Optional[str] = None,
    index_col: str = "C_GEO",
    usecols: Optional[str] = None,
    header: int = 1,
) -> tuple[pd.DataFrame, Optional[pd.Series]]:
    """Load one index's country-level data, splitting off the 'weights'
    row (if present) so it can be inspected separately.

    Excel files (.xlsx/.xls) are read with `sheet`, `usecols`, and
    `header` as in the original script. CSV files are read as-is (these
    options are ignored, since the sample data has no extra header rows
    or unused columns to skip).
    """
    path = Path(path)

    if path.suffix.lower() in {".xlsx", ".xls"}:
        raw = pd.read_excel(path, sheet_name=sheet, usecols=usecols, header=header)
    else:
        raw = pd.read_csv(path)

    raw = raw.set_index(index_col)
    raw = raw[raw.index.notna()]

    weights = raw.loc["weights"] if "weights" in raw.index else None
    data = raw.drop("weights", errors="ignore")

    return data, weights


def _load_local_paths(base_dir: Path) -> dict[str, str]:
    """Read optional path overrides from data_paths.txt next to the config
    file. This file is git-ignored (see config/data_paths.example.txt for
    the expected format), so it's a safe place to put real, machine-specific
    index file paths without ever committing or sharing them.
    """
    local_paths = {}
    path_file = base_dir / "data_paths.txt"
    if path_file.is_file():
        with open(path_file, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key, value = key.strip(), value.strip()
                if value:
                    local_paths[key] = value
    return local_paths


def load_config(config_path: str | Path) -> dict:
    """Load the run configuration (indices, file paths, year, output dir).

    If data_paths.txt exists next to the config file, it can override
    each index's `path` in two ways (checked in this order, per index):

    1. `<INDEX>_PATH` (e.g. `SDGI_PATH`) — a full path override for that
       one index.
    2. `DATA_DIR` — a root folder, combined with that index's `filename`
       (set in config/indices.yaml, relative to DATA_DIR) to build the
       full path. This matches the original data layout: one subfolder
       per index under a common root.

    If neither applies, the index's sample-data `path` from
    config/indices.yaml is used unchanged. data_paths.txt is git-ignored,
    so real data paths never need to touch a tracked file.
    """
    config_path = Path(config_path)
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # Resolve relative data paths against the config file's own directory,
    # so the config can be run from anywhere.
    base_dir = config_path.parent
    local_paths = _load_local_paths(base_dir)
    data_dir = local_paths.get("DATA_DIR")

    for idx_name, idx_cfg in config["indices"].items():
        override_key = f"{idx_name.upper()}_PATH"
        if override_key in local_paths:
            idx_cfg["path"] = local_paths[override_key]
        elif data_dir and "filename" in idx_cfg:
            idx_cfg["path"] = str(Path(data_dir) / idx_cfg["filename"])

        idx_path = Path(idx_cfg["path"])
        if not idx_path.is_absolute():
            idx_cfg["path"] = str((base_dir / idx_path).resolve())

    return config


def load_all_indices(config: dict) -> tuple[dict[str, pd.DataFrame], dict[str, pd.Series]]:
    """Load every index listed in the config. Returns (data_dict, weights_dict)."""
    data_dict = {}
    weights_dict = {}

    for idx_name, idx_cfg in config["indices"].items():
        sheet = idx_cfg.get("sheet")
        if sheet is None and "year" in config:
            sheet = str(config["year"])

        data, weights = load_index_data(
            idx_cfg["path"],
            sheet=sheet,
            usecols=idx_cfg.get("usecols"),
            header=idx_cfg.get("header", 1),
        )
        data_dict[idx_name] = data
        if weights is not None:
            weights_dict[idx_name] = weights

    return data_dict, weights_dict
