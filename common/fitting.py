"""Shared fitting and curve-inversion helpers for CHM 3915 notebooks."""

import numpy as np


def r_squared(x, y, polynomial):
    """Calculate R-squared without requiring a fitting-specific package."""
    y = np.asarray(y, dtype=float)
    residual = y - polynomial(np.asarray(x, dtype=float))
    total = y - np.mean(y)
    denominator = float(np.dot(total, total))
    if denominator == 0:
        return 1.0 if float(np.dot(residual, residual)) == 0 else 0.0
    return 1.0 - float(np.dot(residual, residual) / denominator)


def polynomial_fit(x, y, degree=1):
    """Fit a polynomial and return its polynomial object, coefficients, covariance, and R-squared."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    coefficients, covariance = np.polyfit(x, y, degree, cov=True)
    polynomial = np.poly1d(coefficients)
    return polynomial, coefficients, covariance, r_squared(x, y, polynomial)


def linear_fit(x, y):
    """Fit y = slope*x + intercept and return a result dictionary."""
    polynomial, coefficients, covariance, r_squared = polynomial_fit(x, y, 1)
    return {
        "polynomial": polynomial,
        "slope": float(coefficients[0]),
        "intercept": float(coefficients[1]),
        "slope_error": float(np.sqrt(covariance[0, 0])) ,
        "intercept_error": float(np.sqrt(covariance[1, 1])) ,
        "r_squared": float(r_squared),
    }


def load_sorted_curve(excel_path, x_column, y_column, sheet_name="Sheet1"):
    """Load and sort an x/y calibration curve from an Excel workbook."""
    import pandas as pd

    frame = pd.read_excel(excel_path, sheet_name=sheet_name, engine="openpyxl")
    missing = [column for column in (x_column, y_column) if column not in frame.columns]
    if missing:
        raise ValueError(
            f"Missing column(s) {missing} in sheet {sheet_name!r}; "
            f"found {list(frame.columns)}"
        )
    frame = frame.dropna(subset=[x_column, y_column]).copy()
    x = frame[x_column].to_numpy(dtype=float)
    y = frame[y_column].to_numpy(dtype=float)
    order = np.argsort(y)
    return x[order], y[order]


def invert_with_extrapolation(y_target, x_sorted, y_sorted):
    """Invert a monotonic calibration curve by interpolation or terminal-segment extrapolation."""
    y_target = float(y_target)
    y_min, y_max = float(np.min(y_sorted)), float(np.max(y_sorted))
    increasing = y_sorted[-1] >= y_sorted[0]

    in_range = y_min <= y_target <= y_max
    if in_range:
        index = np.clip(np.searchsorted(y_sorted, y_target), 1, len(y_sorted) - 1)
        y1, y2 = y_sorted[index - 1], y_sorted[index]
        x1, x2 = x_sorted[index - 1], x_sorted[index]
        fraction = 0.0 if y2 == y1 else (y_target - y1) / (y2 - y1)
        estimate = x1 + fraction * (x2 - x1)
        return float(estimate), {"status": "interpolated", "segment": (int(index - 1), int(index))}

    if (increasing and y_target < y_min) or (not increasing and y_target > y_min):
        y1, y2 = y_sorted[0], y_sorted[1]
        x1, x2 = x_sorted[0], x_sorted[1]
        segment = "head"
    else:
        y1, y2 = y_sorted[-2], y_sorted[-1]
        x1, x2 = x_sorted[-2], x_sorted[-1]
        segment = "tail"

    slope = 0.0 if y2 == y1 else (x2 - x1) / (y2 - y1)
    estimate = x1 + slope * (y_target - y1)
    warning = None
    if estimate < 0:
        warning = f"Extrapolated value {estimate:.6g} is below the physical minimum (0)"
    elif estimate > 1:
        warning = f"Extrapolated value {estimate:.6g} exceeds the physical maximum (1)"
    return float(estimate), {
        "status": "extrapolated_linear",
        "segment": segment,
        "warning": warning,
        "y_range": (y_min, y_max),
    }
