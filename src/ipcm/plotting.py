"""Plotting functions for every figure produced by the IPCM analysis.

Each function saves its figure to `output_dir` and returns the
DataFrame of the data actually plotted, so the caller can also export it
to the results workbook. This mirrors the original analysis script's
figures one-for-one (Figures 1, 2, 3, 4, 5, 6, and SM1 in the paper) —
see README for the mapping.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from .metrics import iter_pairs, SUB_DIMENSIONS

DEFAULT_MARKERS = {
    "sdgi": "o", "tpi": "s", "ssi": "^", "ggi": "D", "hdi": "v", "gsci": "P",
}
DIM_MARKERS = {"idx": "o", "economy": "s", "society": "^", "environment": "D"}
DIM_COLORS = {"economy": "#1f77b4", "society": "#2ca02c", "environment": "#d62728"}


def _markers_for(idx_names: list[str]) -> dict:
    """Fall back to cycling through the default marker set for any index
    name not covered by DEFAULT_MARKERS (e.g. a custom config)."""
    shapes = ["o", "s", "^", "D", "v", "P", "X", "*"]
    return {name: DEFAULT_MARKERS.get(name, shapes[i % len(shapes)]) for i, name in enumerate(idx_names)}


def add_d_background(ax, alpha: float = 0.2):
    """Shade the axes by disagreement band, using the same thresholds as
    metrics.classify_disagreement."""
    x = np.linspace(-1, 1, 800)
    y = np.linspace(-100, 100, 800)
    X, Y = np.meshgrid(x, y)
    D = alpha * np.abs(X) + (1 - alpha) * (np.abs(Y) / 100)

    zones = np.zeros_like(D)
    zones[(D >= 0.05) & (D < 0.10)] = 1
    zones[(D >= 0.10) & (D < 0.20)] = 2
    zones[(D >= 0.20) & (D < 0.30)] = 3
    zones[D >= 0.30] = 4

    cmap = ListedColormap(["#d9f0d3", "#a6d96a", "#fee08b", "#fdae61", "#d73027"])

    ax.imshow(zones, extent=[-1, 1, -100, 100], origin="lower", aspect="auto",
              cmap=cmap, alpha=0.45, zorder=0)


# ---------------------------------------------------------------------
# Figure 1: possibility space (legend/template plot, no real data)
# ---------------------------------------------------------------------
def figure_possibility_space(output_dir: Path):
    fig, ax = plt.subplots(figsize=(11, 7))
    add_d_background(ax)
    ax.axvline(0, linestyle="--", linewidth=1)
    ax.axhline(0, linestyle="--", linewidth=1)
    ax.set_xlim(-1.02, 1.02)
    ax.set_ylim(-100, 100)
    ax.set_xlabel("Net wins for Index 1")
    ax.set_ylabel("Median difference (Index 1 − Index 2)")

    legend_elements = [
        Patch(facecolor="#d9f0d3", edgecolor="k", label="Very small disagreement"),
        Patch(facecolor="#a6d96a", edgecolor="k", label="Small disagreement"),
        Patch(facecolor="#fee08b", edgecolor="k", label="Moderate disagreement"),
        Patch(facecolor="#fdae61", edgecolor="k", label="Large disagreement"),
        Patch(facecolor="#d73027", edgecolor="k", label="Very large disagreement"),
    ]
    ax.legend(handles=legend_elements, loc="upper right", frameon=True)

    plt.tight_layout()
    plt.savefig(Path(output_dir) / "pairwise_map_basic.jpg", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------
# Figure 2: index-level comparison, one subplot per reference index
# ---------------------------------------------------------------------
def figure_idx_subplots(results_dict: dict, idx_names: list[str], output_dir: Path) -> pd.DataFrame:
    dim = "idx"
    results_dim = results_dict[dim]

    fig, axes = plt.subplots(3, 2, figsize=(12, 12), sharex=True, sharey=True)
    axes = axes.ravel()

    rows = []
    for ax, idx1 in zip(axes, idx_names):
        add_d_background(ax)
        ax.axvline(0, linestyle="--", linewidth=1, color="black")
        ax.axhline(0, linestyle="--", linewidth=1, color="black")

        for idx2 in idx_names:
            if idx1 == idx2:
                continue
            net_wins = results_dim.loc[f"net_wins_{idx2}", idx1]
            median_diff = results_dim.loc[f"median_diff_{idx2}", idx1]
            if net_wins == "-" or pd.isna(net_wins):
                continue

            rows.append({"idx1": idx1, "idx2": idx2,
                         "net_wins": float(net_wins), "median_diff": float(median_diff)})

            ax.scatter(float(net_wins), float(median_diff), marker=DIM_MARKERS[dim],
                       s=50, edgecolor="black", linewidth=0.4, zorder=10)
            ax.text(float(net_wins) + 0.015, float(median_diff) + 0.4,
                    idx2.upper(), fontsize=7, zorder=11)

        ax.set_title(idx1.upper())
        ax.set_xlim(-1.02, 1.02)
        ax.set_ylim(-100, 100)

    fig.supxlabel("Net wins for Index 1")
    fig.supylabel("Median difference (Index 1 − Index 2)")
    plt.tight_layout()
    plt.savefig(Path(output_dir) / "pairwise_map_idx_subplots.jpg", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------
# Figure 4: dimension-level comparison, one subplot per reference index
# ---------------------------------------------------------------------
def figure_dim_subplots(results_dict: dict, idx_names: list[str], output_dir: Path) -> pd.DataFrame:
    fig, axes = plt.subplots(3, 2, figsize=(12, 12), sharex=True, sharey=True)
    axes = axes.ravel()

    rows = []
    for ax, idx1 in zip(axes, idx_names):
        add_d_background(ax)
        ax.axvline(0, linestyle="--", linewidth=1, color="black")
        ax.axhline(0, linestyle="--", linewidth=1, color="black")

        for dim in SUB_DIMENSIONS:
            results_dim = results_dict[dim]
            for idx2 in idx_names:
                if idx1 == idx2:
                    continue
                net_wins = results_dim.loc[f"net_wins_{idx2}", idx1]
                median_diff = results_dim.loc[f"median_diff_{idx2}", idx1]
                if net_wins == "-" or pd.isna(net_wins):
                    continue

                rows.append({"idx1": idx1, "idx2": idx2, "dimension": dim,
                             "net_wins": float(net_wins), "median_diff": float(median_diff)})

                ax.scatter(float(net_wins), float(median_diff), marker=DIM_MARKERS[dim],
                           s=50, color=DIM_COLORS[dim], edgecolor="black", linewidth=0.4, zorder=10)
                ax.text(float(net_wins) + 0.015, float(median_diff) + 0.4,
                        idx2.upper(), fontsize=7, zorder=11)

        ax.set_title(idx1.upper())
        ax.set_xlim(-1.02, 1.02)
        ax.set_ylim(-100, 100)

    fig.supxlabel("Net wins for Index 1")
    fig.supylabel("Median difference (Index 1 − Index 2)")

    from matplotlib.lines import Line2D
    dim_handles = [
        Line2D([0], [0], marker=DIM_MARKERS[d], color="w", markerfacecolor=DIM_COLORS[d],
               markeredgecolor="black", markersize=8, linestyle="None", label=d.capitalize())
        for d in SUB_DIMENSIONS
    ]
    fig.legend(handles=dim_handles, loc="center left", bbox_to_anchor=(0.72, 0.00), frameon=False)

    plt.tight_layout()
    plt.savefig(Path(output_dir) / "pairwise_map_dimensions_subplots.jpg", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------
# Figure 5: IPCM results binned by Pearson correlation range
# ---------------------------------------------------------------------
def figure_pearson_bins(results_dict: dict, idx_names: list[str], output_dir: Path) -> pd.DataFrame:
    pearson_bins = [
        (-1, 0.2, "Pearson < 0.2"),
        (0.2, 0.4, "0.2 ≤ Pearson < 0.4"),
        (0.4, 0.6, "0.4 ≤ Pearson < 0.6"),
        (0.6, 0.8, "0.6 ≤ Pearson < 0.8"),
        (0.8, 1.01, "Pearson ≥ 0.8"),
    ]

    rows = []
    for dim, results_dim in results_dict.items():
        for idx1, idx2 in iter_pairs(idx_names):
            pearson = results_dim.loc[f"pearson_{idx2}", idx1]
            net_wins = results_dim.loc[f"net_wins_{idx2}", idx1]
            median_diff = results_dim.loc[f"median_diff_{idx2}", idx1]
            if net_wins == "-" or pd.isna(net_wins) or pd.isna(pearson):
                continue
            rows.append({"dimension": dim, "idx1": idx1, "idx2": idx2, "pair": f"{idx1} vs {idx2}",
                         "pearson": float(pearson), "net_wins": float(net_wins),
                         "median_diff": float(median_diff)})

    df_pearson = pd.DataFrame(rows)

    fig, axes = plt.subplots(2, 3, figsize=(14, 8), sharex=True, sharey=True)
    axes = axes.ravel()

    for ax, (low, high, label) in zip(axes, pearson_bins):
        add_d_background(ax)
        df_sub = df_pearson[(df_pearson["pearson"] >= low) & (df_pearson["pearson"] < high)]
        ax.scatter(df_sub["net_wins"], df_sub["median_diff"], s=45, color="black", zorder=10)
        ax.axvline(0, linestyle="--", linewidth=1, color="black")
        ax.axhline(0, linestyle="--", linewidth=1, color="black")
        ax.set_xlim(-1.02, 1.02)
        ax.set_title(f"{label} (n={len(df_sub)})")

    axes[-1].remove()
    fig.supxlabel("Net wins for Index 1")
    fig.supylabel("Median difference (Index 1 − Index 2)")

    ymax = max(abs(df_pearson["median_diff"]).max(), 10) if not df_pearson.empty else 10
    for ax in axes[:-1]:
        ax.set_ylim(-ymax * 1.1, ymax * 1.1)

    plt.tight_layout()
    plt.savefig(Path(output_dir) / "pairwise_map_by_pearson.jpg", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return df_pearson


# ---------------------------------------------------------------------
# Figure 6: Pearson correlation vs. |net wins| / |median diff|
# ---------------------------------------------------------------------
def figure_pearson_vs_metrics(df_pearson: pd.DataFrame, output_dir: Path) -> pd.DataFrame:
    df_pearson = df_pearson.copy()
    df_pearson["abs_net_wins"] = df_pearson["net_wins"].abs()
    df_pearson["abs_median_diff"] = df_pearson["median_diff"].abs()

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    axes[0].scatter(df_pearson["pearson"], df_pearson["abs_net_wins"], s=40)
    axes[0].set_xlabel("Pearson coefficient")
    axes[0].set_ylabel("|Net wins for Index 1|")
    r_nw = df_pearson["pearson"].corr(df_pearson["abs_net_wins"], method="pearson")
    axes[0].text(0.05, 0.95, f"r = {r_nw:.2f}", transform=axes[0].transAxes, va="top")

    axes[1].scatter(df_pearson["pearson"], df_pearson["abs_median_diff"], s=40)
    axes[1].set_xlabel("Pearson coefficient")
    axes[1].set_ylabel("|Median difference (Index 1 − Index 2)|")
    r_md = df_pearson["pearson"].corr(df_pearson["abs_median_diff"], method="pearson")
    axes[1].text(0.05, 0.95, f"r = {r_md:.2f}", transform=axes[1].transAxes, va="top")

    plt.tight_layout()
    plt.savefig(Path(output_dir) / "pearson_vs_ipcm_metrics.jpg", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return df_pearson[["dimension", "pair", "pearson", "abs_net_wins", "abs_median_diff"]]


def build_corr_matrix(results_dim: pd.DataFrame, method: str, idx_names: list[str]) -> pd.DataFrame:
    mat = pd.DataFrame(index=idx_names, columns=idx_names, dtype=float)
    for idx2 in idx_names:
        for idx1 in idx_names:
            mat.loc[idx2, idx1] = 1.0 if idx1 == idx2 else results_dim.loc[f"{method}_{idx2}", idx1]
    return mat


def _draw_corr_matrix(ax, mat: pd.DataFrame, idx_names: list[str], title: str, fontsize: int = 8):
    im = ax.imshow(mat.values.astype(float), vmin=-1, vmax=1, cmap="RdBu_r")
    ax.set_xticks(range(len(idx_names)))
    ax.set_yticks(range(len(idx_names)))
    ax.set_xticklabels([i.upper() for i in idx_names], rotation=45, ha="right")
    ax.set_yticklabels([i.upper() for i in idx_names])
    for i in range(len(idx_names)):
        for j in range(len(idx_names)):
            val = mat.values[i, j]
            if pd.isna(val):
                continue
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=fontsize,
                    color="white" if abs(val) > 0.6 else "black")
    ax.set_title(title)
    return im


# ---------------------------------------------------------------------
# Figure 3: index-level Pearson vs Spearman correlation matrices
# ---------------------------------------------------------------------
def figure_corr_matrix_idx(results_dict: dict, idx_names: list[str], output_dir: Path):
    results_idx = results_dict["idx"]
    pearson_matrix = build_corr_matrix(results_idx, "pearson", idx_names)
    spearman_matrix = build_corr_matrix(results_idx, "spearman", idx_names)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    im = _draw_corr_matrix(axes[0], pearson_matrix, idx_names, "Pearson correlation (index level)")
    _draw_corr_matrix(axes[1], spearman_matrix, idx_names, "Spearman correlation (index level)")
    fig.colorbar(im, ax=axes, fraction=0.025, pad=0.02, label="Correlation coefficient")

    plt.savefig(Path(output_dir) / "correlation_matrices_idx.jpg", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return pearson_matrix, spearman_matrix


# ---------------------------------------------------------------------
# Figure SM1: dimension-level Pearson vs Spearman correlation matrices
# ---------------------------------------------------------------------
def figure_corr_matrix_by_dimension(results_dict: dict, idx_names: list[str], output_dir: Path):
    corr_matrices = {}
    for dim in SUB_DIMENSIONS:
        results_dim = results_dict[dim]
        corr_matrices[dim] = {
            "pearson": build_corr_matrix(results_dim, "pearson", idx_names),
            "spearman": build_corr_matrix(results_dim, "spearman", idx_names),
        }

    fig, axes = plt.subplots(3, 2, figsize=(13, 15))
    im = None
    for row, dim in enumerate(SUB_DIMENSIONS):
        for col, method in enumerate(["pearson", "spearman"]):
            mat = corr_matrices[dim][method]
            method_label = "Pearson correlation" if method == "pearson" else "Spearman correlation"
            im = _draw_corr_matrix(axes[row, col], mat, idx_names, f"{method_label} ({dim})", fontsize=7)

    fig.colorbar(im, ax=axes, fraction=0.02, pad=0.02, label="Correlation coefficient")
    plt.savefig(Path(output_dir) / "correlation_matrices_by_dimension.jpg", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return corr_matrices
