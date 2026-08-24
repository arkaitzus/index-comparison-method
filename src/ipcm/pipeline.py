"""Orchestrates the full IPCM analysis: load data, compute metrics,
produce every figure from the paper, and export the underlying results
to a single Excel workbook (one sheet per figure).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import plotting
from .io import load_all_indices, load_config
from .metrics import build_results_dict, classify_disagreement


def run(config_path: str | Path) -> Path:
    """Run the full analysis described by the config file. Returns the
    output directory used."""
    config = load_config(config_path)

    idx_names = list(config["indices"].keys())
    dimensions = config.get("dimensions", ["idx", "economy", "society", "environment"])

    output_dir = Path(config.get("output_dir", "outputs"))
    output_dir.mkdir(parents=True, exist_ok=True)

    data_dict, _weights_dict = load_all_indices(config)

    results_dict = build_results_dict(data_dict, dimensions, idx_names)

    workbook_path = output_dir / "ResultsFigures.xlsx"
    with pd.ExcelWriter(workbook_path, engine="openpyxl") as excel_writer:

        # Figure 1 — possibility space (no data to export, legend only)
        plotting.figure_possibility_space(output_dir)

        # Figure 2 — index-level comparison
        df_idx = plotting.figure_idx_subplots(results_dict, idx_names, output_dir)
        df_idx.to_excel(excel_writer, sheet_name="pairwise_idx_subplots", index=False)

        # Figure 4 — dimension-level comparison
        df_dim = plotting.figure_dim_subplots(results_dict, idx_names, output_dir)
        df_dim.to_excel(excel_writer, sheet_name="pairwise_dimensions_subplots", index=False)

        # Figure 5 — binned by Pearson correlation
        df_pearson = plotting.figure_pearson_bins(results_dict, idx_names, output_dir)
        df_pearson.to_excel(excel_writer, sheet_name="pairwise_by_pearson", index=False)

        # Figure 6 — Pearson vs. IPCM metrics
        df_metrics = plotting.figure_pearson_vs_metrics(df_pearson, output_dir)
        df_metrics.to_excel(excel_writer, sheet_name="pearson_vs_ipcm_metrics", index=False)

        # Figure 3 — index-level correlation matrices
        pearson_matrix, spearman_matrix = plotting.figure_corr_matrix_idx(
            results_dict, idx_names, output_dir
        )
        pearson_matrix.to_excel(excel_writer, sheet_name="pearson_matrix_idx")
        spearman_matrix.to_excel(excel_writer, sheet_name="spearman_matrix_idx")

        # Figure SM1 — dimension-level correlation matrices
        corr_matrices = plotting.figure_corr_matrix_by_dimension(results_dict, idx_names, output_dir)
        for dim, matrices in corr_matrices.items():
            matrices["pearson"].to_excel(excel_writer, sheet_name=f"pearson_matrix_{dim}"[:31])
            matrices["spearman"].to_excel(excel_writer, sheet_name=f"spearman_matrix_{dim}"[:31])

        # Disagreement classification — one row per ordered index pair per
        # dimension, with net wins, median difference, and the
        # disagreement band assigned by classify_disagreement(). Reuses
        # the (idx1, idx2, dimension, net_wins, median_diff) population
        # already computed for Figures 5/6. Indices with no aggregate
        # score for a given dimension (e.g. SSI has none at 'idx' level)
        # are absent from those rows, same as in Figures 2 and 3 — this
        # falls out naturally from the missing-data handling already in
        # build_results_dict, no special-casing needed here.
        df_pearson["disagreement"] = df_pearson.apply(
            lambda row: classify_disagreement(row["net_wins"], row["median_diff"]), axis=1
        )
        df_disagreement = df_pearson[
            ["idx1", "idx2", "dimension", "net_wins", "median_diff", "disagreement"]
        ]
        df_disagreement.to_excel(excel_writer, sheet_name="disagreement_classification", index=False)

    print(f"Saved figures and {workbook_path}")
    return output_dir
