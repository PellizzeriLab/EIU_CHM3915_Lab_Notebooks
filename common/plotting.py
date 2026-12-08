"""Shared plotting helpers for CHM 3915 notebooks."""

import matplotlib.pyplot as plt


def new_figure(width=6, height=4, dpi=600, ax=None):
    """Create or select publication-ready axes."""
    if ax is not None:
        return ax.figure, ax
    return plt.subplots(figsize=(width, height), dpi=dpi)


def plot_line(ax, x, y, fmt="o-", label="data", **kwargs):
    """Plot a line or marker series on the supplied axes."""
    return ax.plot(x, y, fmt, label=label, **kwargs)


def plot_errorbar(ax, x, y, yerr=None, xerr=None, fmt="o", color="k",
                  label="data", capsize=8, **kwargs):
    """Plot measured values with optional x and y uncertainties."""
    return ax.errorbar(
        x, y, yerr=yerr, xerr=xerr, fmt=fmt, capsize=capsize,
        color=color, label=label, **kwargs
    )


def format_axes(ax, xlabel=None, ylabel=None, title=None):
    """Apply consistent axis labels and title."""
    if xlabel is not None:
        ax.set_xlabel(xlabel)
    if ylabel is not None:
        ax.set_ylabel(ylabel)
    if title is not None:
        ax.set_title(title)
    return ax
