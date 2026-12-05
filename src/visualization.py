"""
visualization.py
================
Reusable visualization functions for the Smart City Parking Occupancy &
Pricing Visualizer project.

All charts are extracted from ``notebooks/03_data_visualization.ipynb`` and keep
the original chart types, calculations, labels, titles and styling.

Every function:
    * accepts the cleaned DataFrame produced by ``src/preprocessing.py``
      (``data/processed/cleaned_parking_data.csv``) as its first argument,
    * validates that the required columns exist (raises ``MissingColumnsError``),
    * returns a ``matplotlib.figure.Figure`` so it can be used directly in a
      Streamlit dashboard (``st.pyplot(fig)``) or saved to disk,
    * never modifies the DataFrame passed in.

"""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, Iterable, Optional, Sequence, Tuple, Union

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure

# Same global style as the notebook
sns.set_style("whitegrid")

__all__ = [
    "MissingColumnsError",
    "plot_location_map",
    "plot_capacity_utilization_by_facility",
    "plot_zone_hourly_occupancy_heatmap",
    "plot_daily_occupancy_trend",
    "plot_facility_revenue",
    "plot_zone_revenue",
    "plot_zone_average_hourly_rate",
    "plot_zone_combined_analysis",
    "plot_hourly_revenue",
    "generate_all_visualizations",
]

FigSize = Tuple[float, float]
PathLike = Union[str, Path]


# --------------------------------------------------------------------------- #
# Shared helpers
# --------------------------------------------------------------------------- #
class MissingColumnsError(ValueError):
    """Raised when the DataFrame lacks columns required by a visualization."""


def _validate(df: pd.DataFrame, required: Iterable[str], chart: str) -> None:
    """Check that ``df`` is a non-empty DataFrame containing ``required`` columns."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"{chart}: expected a pandas DataFrame, got {type(df).__name__}.")
    if df.empty:
        raise ValueError(f"{chart}: the DataFrame is empty.")
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise MissingColumnsError(
            f"{chart}: missing required column(s) {missing}. "
            f"Available columns: {df.columns.tolist()}"
        )


def _finish(fig: Figure, show: bool, save_path: Optional[PathLike]) -> Figure:
    """Apply tight layout, optionally save/show the figure, and return it."""
    fig.tight_layout()
    if save_path is not None:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    if show:
        plt.show()
    return fig


def _sorted_barplot(
    df: pd.DataFrame,
    *,
    chart: str,
    group_col: str,
    value_col: str,
    agg: str,
    figsize: FigSize,
    title: str,
    xlabel: str,
    ylabel: str,
    rotation: int,
    ha: Optional[str],
    show: bool,
    save_path: Optional[PathLike],
) -> Figure:
    """Seaborn bar chart of ``agg(value_col)`` per ``group_col``, sorted descending.

    Shared by the facility revenue, zone revenue and zone pricing charts, which
    use identical logic in the notebook.
    """
    _validate(df, [group_col, value_col], chart)

    data = (
        df.groupby(group_col)[value_col]
        .agg(agg)
        .sort_values(ascending=False)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=figsize)
    sns.barplot(data=data, x=group_col, y=value_col, color="skyblue", ax=ax)

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if ha:
        plt.setp(ax.get_xticklabels(), rotation=rotation, ha=ha)
    else:
        plt.setp(ax.get_xticklabels(), rotation=rotation)

    return _finish(fig, show, save_path)


# --------------------------------------------------------------------------- #
# Geographic view
# --------------------------------------------------------------------------- #
def plot_location_map(
    df: pd.DataFrame,
    figsize: FigSize = (12, 8),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Scatter plot of facility locations coloured by occupancy percentage.

    Required columns: ``longitude``, ``latitude``, ``occupancy_percentage``.
    """
    _validate(df, ["longitude", "latitude", "occupancy_percentage"], "plot_location_map")

    fig, ax = plt.subplots(figsize=figsize)

    scatter = ax.scatter(
        df["longitude"],
        df["latitude"],
        c=df["occupancy_percentage"],
        cmap="RdYlGn_r",
        s=30,
    )

    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_title("Parking Facilities Location Map")
    fig.colorbar(scatter, ax=ax, label="Occupancy Percentage")
    ax.grid()

    return _finish(fig, show, save_path)


# --------------------------------------------------------------------------- #
# Facility-wise analysis
# --------------------------------------------------------------------------- #
def plot_capacity_utilization_by_facility(
    df: pd.DataFrame,
    figsize: FigSize = (15, 7),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Stacked bar chart of average occupied vs. available bays per facility.

    Required columns: ``facility_id``, ``occupied_bays``, ``available_bays``.
    """
    _validate(
        df,
        ["facility_id", "occupied_bays", "available_bays"],
        "plot_capacity_utilization_by_facility",
    )

    # Average occupied and available bays
    capacity_data = (
        df.groupby("facility_id")[["occupied_bays", "available_bays"]]
        .mean()
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=figsize)

    ax.bar(
        capacity_data["facility_id"],
        capacity_data["occupied_bays"],
        label="Occupied Bays",
        color="tomato",
    )
    ax.bar(
        capacity_data["facility_id"],
        capacity_data["available_bays"],
        bottom=capacity_data["occupied_bays"],
        label="Available Bays",
        color="skyblue",
    )

    ax.set_title("Parking Capacity Utilization by Facility")
    ax.set_xlabel("Parking Facility")
    ax.set_ylabel("Average Number of Bays")
    plt.setp(ax.get_xticklabels(), rotation=90)
    ax.legend()

    return _finish(fig, show, save_path)


def plot_facility_revenue(
    df: pd.DataFrame,
    figsize: FigSize = (15, 7),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Bar chart of total estimated revenue per facility (sorted, descending).

    Required columns: ``facility_id``, ``estimated_revenue_bdt``.
    """
    return _sorted_barplot(
        df,
        chart="plot_facility_revenue",
        group_col="facility_id",
        value_col="estimated_revenue_bdt",
        agg="sum",
        figsize=figsize,
        title="Total Estimated Revenue by Parking Facility",
        xlabel="Parking Facility",
        ylabel="Total Estimated Revenue (BDT)",
        rotation=90,
        ha=None,
        show=show,
        save_path=save_path,
    )


# --------------------------------------------------------------------------- #
# Zone-wise analysis
# --------------------------------------------------------------------------- #
def plot_zone_hourly_occupancy_heatmap(
    df: pd.DataFrame,
    figsize: FigSize = (16, 7),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Heatmap of average occupancy (%) by zone and hour of the day.

    Required columns: ``zone_name``, ``hour``, ``occupancy_percentage``.
    """
    _validate(
        df,
        ["zone_name", "hour", "occupancy_percentage"],
        "plot_zone_hourly_occupancy_heatmap",
    )

    # Average occupancy by zone and hour
    hourly_demand = df.pivot_table(
        index="zone_name",
        columns="hour",
        values="occupancy_percentage",
        aggfunc="mean",
    )

    fig, ax = plt.subplots(figsize=figsize)

    sns.heatmap(
        hourly_demand,
        cmap="YlOrRd",
        annot=True,
        fmt=".0f",
        linewidths=0.5,
        cbar_kws={"label": "Average Occupancy (%)"},
        ax=ax,
    )

    ax.set_title("Hourly Parking Demand Across Different Zones")
    ax.set_xlabel("Hour of the Day")
    ax.set_ylabel("Parking Zone")

    return _finish(fig, show, save_path)


def plot_zone_revenue(
    df: pd.DataFrame,
    figsize: FigSize = (12, 7),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Bar chart of total estimated revenue per zone (sorted, descending).

    Required columns: ``zone_name``, ``estimated_revenue_bdt``.
    """
    return _sorted_barplot(
        df,
        chart="plot_zone_revenue",
        group_col="zone_name",
        value_col="estimated_revenue_bdt",
        agg="sum",
        figsize=figsize,
        title="Total Estimated Revenue by Parking Zone",
        xlabel="Parking Zone",
        ylabel="Total Estimated Revenue (BDT)",
        rotation=45,
        ha="right",
        show=show,
        save_path=save_path,
    )


def plot_zone_average_hourly_rate(
    df: pd.DataFrame,
    figsize: FigSize = (12, 7),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Bar chart of average hourly parking rate per zone (sorted, descending).

    Required columns: ``zone_name``, ``hourly_rate_bdt``.
    """
    return _sorted_barplot(
        df,
        chart="plot_zone_average_hourly_rate",
        group_col="zone_name",
        value_col="hourly_rate_bdt",
        agg="mean",
        figsize=figsize,
        title="Average Hourly Parking Rate by Zone",
        xlabel="Parking Zone",
        ylabel="Average Hourly Rate (BDT)",
        rotation=45,
        ha="right",
        show=show,
        save_path=save_path,
    )


def plot_zone_combined_analysis(
    df: pd.DataFrame,
    figsize: FigSize = (12, 8),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Bubble chart combining occupancy, pricing and revenue by zone.

    x = average hourly rate, y = average occupancy (%), bubble size = total
    estimated revenue, colour = average occupancy.

    Required columns: ``zone_name``, ``occupancy_percentage``,
    ``hourly_rate_bdt``, ``estimated_revenue_bdt``.
    """
    _validate(
        df,
        ["zone_name", "occupancy_percentage", "hourly_rate_bdt", "estimated_revenue_bdt"],
        "plot_zone_combined_analysis",
    )

    # Zone-wise average occupancy, average rate and total revenue
    zone_analysis = (
        df.groupby("zone_name")
        .agg(
            avg_occupancy=("occupancy_percentage", "mean"),
            avg_rate=("hourly_rate_bdt", "mean"),
            total_revenue=("estimated_revenue_bdt", "sum"),
        )
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=figsize)

    scatter = ax.scatter(
        zone_analysis["avg_rate"],
        zone_analysis["avg_occupancy"],
        s=zone_analysis["total_revenue"] / 3000,
        c=zone_analysis["avg_occupancy"],
        cmap="viridis",
        alpha=0.8,
        edgecolors="black",
    )

    # Zone labels
    for _, row in zone_analysis.iterrows():
        ax.annotate(
            row["zone_name"],
            (row["avg_rate"], row["avg_occupancy"]),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=8,
        )

    fig.colorbar(scatter, ax=ax, label="Average Occupancy (%)")

    ax.set_title("Parking Occupancy, Pricing and Revenue Analysis by Zone")
    ax.set_xlabel("Average Hourly Parking Rate (BDT)")
    ax.set_ylabel("Average Occupancy (%)")
    ax.grid(alpha=0.3)

    return _finish(fig, show, save_path)


# --------------------------------------------------------------------------- #
# Time-based analysis
# --------------------------------------------------------------------------- #
def plot_daily_occupancy_trend(
    df: pd.DataFrame,
    figsize: FigSize = (14, 6),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Line chart of daily average parking occupancy (%).

    Required columns: ``timestamp``, ``occupancy_percentage``.
    """
    _validate(df, ["timestamp", "occupancy_percentage"], "plot_daily_occupancy_trend")

    # Works whether ``timestamp`` was loaded with parse_dates or as plain text
    timestamps = pd.to_datetime(df["timestamp"])

    # Daily average occupancy
    daily_occupancy = (
        df.groupby(timestamps.dt.date)["occupancy_percentage"].mean().reset_index()
    )

    fig, ax = plt.subplots(figsize=figsize)

    ax.plot(
        daily_occupancy["timestamp"],
        daily_occupancy["occupancy_percentage"],
        marker="o",
        linewidth=2,
        markersize=5,
    )

    ax.set_title("Daily Average Parking Occupancy Trend")
    ax.set_xlabel("Date")
    ax.set_ylabel("Average Occupancy (%)")
    plt.setp(ax.get_xticklabels(), rotation=45)
    ax.grid(alpha=0.3)

    return _finish(fig, show, save_path)


def plot_hourly_revenue(
    df: pd.DataFrame,
    figsize: FigSize = (14, 6),
    show: bool = False,
    save_path: Optional[PathLike] = None,
) -> Figure:
    """Line chart of average estimated revenue for each hour of the day.

    Required columns: ``hour``, ``estimated_revenue_bdt``.
    """
    _validate(df, ["hour", "estimated_revenue_bdt"], "plot_hourly_revenue")

    # Average estimated revenue for each hour
    hourly_revenue = df.groupby("hour")["estimated_revenue_bdt"].mean().reset_index()

    fig, ax = plt.subplots(figsize=figsize)

    ax.plot(
        hourly_revenue["hour"],
        hourly_revenue["estimated_revenue_bdt"],
        marker="o",
        linewidth=2,
        color="teal",
    )

    ax.set_title("Average Hourly Estimated Parking Revenue")
    ax.set_xlabel("Hour of the Day")
    ax.set_ylabel("Average Estimated Revenue (BDT)")
    ax.set_xticks(range(24))
    ax.grid(alpha=0.3)

    return _finish(fig, show, save_path)


# --------------------------------------------------------------------------- #
# Convenience wrapper
# --------------------------------------------------------------------------- #
_ALL_CHARTS: Dict[str, Callable[..., Figure]] = {
    "location_map": plot_location_map,
    "capacity_utilization_by_facility": plot_capacity_utilization_by_facility,
    "zone_hourly_occupancy_heatmap": plot_zone_hourly_occupancy_heatmap,
    "daily_occupancy_trend": plot_daily_occupancy_trend,
    "facility_revenue": plot_facility_revenue,
    "zone_revenue": plot_zone_revenue,
    "zone_average_hourly_rate": plot_zone_average_hourly_rate,
    "zone_combined_analysis": plot_zone_combined_analysis,
    "hourly_revenue": plot_hourly_revenue,
}


def generate_all_visualizations(
    df: pd.DataFrame,
    charts: Optional[Sequence[str]] = None,
) -> Dict[str, Figure]:
    """Build every chart (or the named subset) and return ``{name: Figure}``.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned parking dataset.
    charts : sequence of str, optional
        Keys of ``_ALL_CHARTS`` to build; defaults to all of them.
    """
    names = list(charts) if charts is not None else list(_ALL_CHARTS)
    unknown = [n for n in names if n not in _ALL_CHARTS]
    if unknown:
        raise KeyError(f"Unknown chart name(s) {unknown}. Valid names: {list(_ALL_CHARTS)}")
    return {name: _ALL_CHARTS[name](df) for name in names}


if __name__ == "__main__":
    # Quick manual check: python -m src.visualization
    project_root = Path(__file__).resolve().parent.parent
    data_path = project_root / "data" / "processed" / "cleaned_parking_data.csv"
    data = pd.read_csv(data_path, parse_dates=["timestamp"])
    for fig_name, figure in generate_all_visualizations(data).items():
        print(f"Created: {fig_name}")
    plt.show()