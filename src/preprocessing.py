"""
Smart City Parking Occupancy & Pricing Visualizer
Data Preprocessing

Reusable pipeline extracted from 01_data_preprocessing.ipynb.

Usage (from the project root):
    python src/preprocessing.py
"""

from pathlib import Path

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Project paths (relative to this file: <project>/src/preprocessing.py)
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "synthetic_parking_sensor_logs.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
CLEANED_DATA_PATH = PROCESSED_DIR / "cleaned_parking_data.csv"

# Occupancy status categories (same bins/labels as the notebook)
OCCUPANCY_BINS = [-1, 40, 70, 90, 100]
OCCUPANCY_LABELS = ["Low", "Medium", "High", "Full"]


# ---------------------------------------------------------------------------
# 1. Data loading
# ---------------------------------------------------------------------------
def load_data(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw parking sensor logs from CSV."""
    df = pd.read_csv(path)
    print("Dataset loaded successfully!")
    print("Dataset shape:", df.shape)
    return df


# ---------------------------------------------------------------------------
# 2. Timestamp conversion
# ---------------------------------------------------------------------------
def convert_timestamp(df: pd.DataFrame) -> pd.DataFrame:
    """Convert the timestamp column to datetime (invalid values become NaT)."""
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    print("Timestamp data type:", df["timestamp"].dtype)
    print("Invalid timestamps:", df["timestamp"].isna().sum())
    return df


# ---------------------------------------------------------------------------
# 3. Initial data quality checks
# ---------------------------------------------------------------------------
def check_data_quality(df: pd.DataFrame) -> dict:
    """Run the raw-data validation checks and return the counts."""
    results = {
        "Invalid timestamps": int(df["timestamp"].isna().sum()),
        "Negative occupied bays": int((df["occupied_bays"] < 0).sum()),
        "Occupied bays greater than capacity": int(
            (df["occupied_bays"] > df["capacity"]).sum()
        ),
        "Zero or negative hourly rates": int((df["hourly_rate_bdt"] <= 0).sum()),
        "Invalid capacity": int((df["capacity"] <= 0).sum()),
        "Negative parking duration": int((df["avg_duration_min"] < 0).sum()),
        "Invalid congestion values": int(
            (
                (df["traffic_congestion_index"] < 0)
                | (df["traffic_congestion_index"] > 100)
            ).sum()
        ),
    }

    for name, count in results.items():
        print(f"{name}: {count}")
    return results


# ---------------------------------------------------------------------------
# 4. Duplicate handling
# ---------------------------------------------------------------------------
def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Report duplicates and drop duplicate records based on event_id."""
    print("Total duplicate rows:", df.duplicated().sum())
    print("Duplicate event IDs:", df["event_id"].duplicated().sum())

    before = len(df)
    df = df.drop_duplicates(subset=["event_id"])
    after = len(df)

    print("Rows before:", before)
    print("Rows after:", after)
    print("Duplicate records removed:", before - after)
    return df


# ---------------------------------------------------------------------------
# 5. Missing value handling
# ---------------------------------------------------------------------------
def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    - occupied_bays: per-facility interpolation (time-ordered), then overall
      median for anything left.
    - hourly_rate_bdt: per-facility median imputation, then overall median.
    """
    df = df.copy()

    # Sort by facility and timestamp so interpolation follows time order
    df = df.sort_values(by=["facility_id", "timestamp"]).reset_index(drop=True)

    # occupied_bays
    df["occupied_bays"] = df.groupby("facility_id")["occupied_bays"].transform(
        lambda x: x.interpolate(limit_direction="both")
    )
    df["occupied_bays"] = df["occupied_bays"].fillna(df["occupied_bays"].median())

    # hourly_rate_bdt
    df["hourly_rate_bdt"] = df.groupby("facility_id")["hourly_rate_bdt"].transform(
        lambda x: x.fillna(x.median())
    )
    df["hourly_rate_bdt"] = df["hourly_rate_bdt"].fillna(
        df["hourly_rate_bdt"].median()
    )

    print("Missing values after imputation:")
    print(df[["occupied_bays", "hourly_rate_bdt"]].isnull().sum())
    print("\nTotal missing values in dataset:", df.isnull().sum().sum())
    return df


# ---------------------------------------------------------------------------
# 6. Occupancy validation
# ---------------------------------------------------------------------------
def validate_occupancy(df: pd.DataFrame) -> pd.DataFrame:
    """Clip occupied_bays to [0, capacity] and convert to integers."""
    df = df.copy()

    df["occupied_bays"] = df["occupied_bays"].clip(lower=0, upper=df["capacity"])
    df["occupied_bays"] = df["occupied_bays"].round().astype(int)

    print("Minimum occupied bays:", df["occupied_bays"].min())
    print("Maximum occupied bays:", df["occupied_bays"].max())
    print(
        "Occupied bays greater than capacity:",
        (df["occupied_bays"] > df["capacity"]).sum(),
    )
    print("Negative occupied bays:", (df["occupied_bays"] < 0).sum())
    return df


# ---------------------------------------------------------------------------
# 7. Outlier treatment (IQR capping)
# ---------------------------------------------------------------------------
def _iqr_bounds(series: pd.Series) -> tuple:
    """Return (lower_bound, upper_bound) using the 1.5 * IQR rule."""
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr


def handle_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """
    - hourly_rate_bdt: capped on both sides at the IQR bounds.
    - avg_duration_min: capped at the IQR upper bound only; lower-side values
      are preserved because short stays can be valid.
    """
    df = df.copy()

    lower_rate, upper_rate = _iqr_bounds(df["hourly_rate_bdt"])
    _, upper_duration = _iqr_bounds(df["avg_duration_min"])

    # Counts before capping
    rate_outliers_before = (
        (df["hourly_rate_bdt"] < lower_rate) | (df["hourly_rate_bdt"] > upper_rate)
    ).sum()
    duration_extreme_before = (df["avg_duration_min"] > 600).sum()

    # Apply capping
    df["hourly_rate_bdt"] = df["hourly_rate_bdt"].clip(
        lower=lower_rate, upper=upper_rate
    )
    df["avg_duration_min"] = df["avg_duration_min"].clip(upper=upper_duration)

    print("Hourly Rate Outliers Before:", rate_outliers_before)
    print("Duration Extreme Values Before:", duration_extreme_before)
    print("Hourly Rate Minimum After:", df["hourly_rate_bdt"].min())
    print("Hourly Rate Maximum After:", df["hourly_rate_bdt"].max())
    print("Duration Minimum After:", df["avg_duration_min"].min())
    print("Duration Maximum After:", df["avg_duration_min"].max())
    print("Outlier Handling Completed!")
    return df


# ---------------------------------------------------------------------------
# 8. Feature engineering
# ---------------------------------------------------------------------------
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create occupancy_percentage, available_bays and occupancy_status."""
    df = df.copy()

    df["occupancy_percentage"] = (df["occupied_bays"] / df["capacity"]) * 100
    df["available_bays"] = df["capacity"] - df["occupied_bays"]
    df["occupancy_status"] = pd.cut(
        df["occupancy_percentage"],
        bins=OCCUPANCY_BINS,
        labels=OCCUPANCY_LABELS,
    )

    print("Feature Engineering Completed!")
    return df


# ---------------------------------------------------------------------------
# 9. Revenue calculation
# ---------------------------------------------------------------------------
def recalculate_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Estimated revenue = occupied bays x hourly rate (using cleaned values)."""
    df = df.copy()
    df["estimated_revenue_bdt"] = df["occupied_bays"] * df["hourly_rate_bdt"]

    print("Revenue Recalculation Completed!")
    return df


# ---------------------------------------------------------------------------
# 10. Final validation
# ---------------------------------------------------------------------------
def final_validation(df: pd.DataFrame) -> dict:
    """Run the final consistency checks on the cleaned dataset."""
    expected_revenue = df["occupied_bays"] * df["hourly_rate_bdt"]

    results = {
        "Total Missing Values": int(df.isnull().sum().sum()),
        "Duplicate Event IDs": int(df["event_id"].duplicated().sum()),
        "Occupied Bays Greater Than Capacity": int(
            (df["occupied_bays"] > df["capacity"]).sum()
        ),
        "Negative Available Bays": int((df["available_bays"] < 0).sum()),
        "Invalid Occupancy Percentage": int(
            (
                (df["occupancy_percentage"] < 0) | (df["occupancy_percentage"] > 100)
            ).sum()
        ),
        "Invalid Hourly Rates": int((df["hourly_rate_bdt"] <= 0).sum()),
        "Negative Parking Duration": int((df["avg_duration_min"] < 0).sum()),
        "Revenue Calculation Errors": int(
            (~np.isclose(df["estimated_revenue_bdt"], expected_revenue)).sum()
        ),
    }

    for name, count in results.items():
        print(f"{name}: {count}")

    print("\nFinal Dataset Shape:", df.shape)
    print("\nFinal Data Types:")
    print(df.dtypes)
    return results


# ---------------------------------------------------------------------------
# 11. Export
# ---------------------------------------------------------------------------
def export_cleaned_data(df: pd.DataFrame, path: Path = CLEANED_DATA_PATH) -> None:
    """Save the cleaned dataset to CSV (creates the output folder if needed)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)

    print("Cleaned Dataset Exported Successfully!")
    print("File Location:", path)
    print("Final Dataset Shape:", df.shape)


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------
def run_preprocessing(
    raw_path: Path = RAW_DATA_PATH,
    output_path: Path = CLEANED_DATA_PATH,
) -> pd.DataFrame:
    """Run the full preprocessing pipeline and return the cleaned DataFrame."""
    df = load_data(raw_path)
    df = convert_timestamp(df)
    check_data_quality(df)
    df = remove_duplicates(df)
    df = handle_missing_values(df)
    df = validate_occupancy(df)
    df = handle_outliers(df)
    df = engineer_features(df)
    df = recalculate_revenue(df)
    final_validation(df)
    export_cleaned_data(df, output_path)
    return df


if __name__ == "__main__":
    run_preprocessing()