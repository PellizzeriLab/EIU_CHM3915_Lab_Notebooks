"""Consistent Matplotlib styles for CHM 3915 notebooks."""

import matplotlib as mpl


def set_course_style(font_size=16, title_size=20, line_width=2, marker_size=8):
    """Set course-wide defaults for the active Matplotlib session."""
    mpl.rcParams.update({
        "font.size": font_size,
        "axes.titlesize": title_size,
        "axes.labelsize": font_size,
        "xtick.labelsize": font_size - 2,
        "ytick.labelsize": font_size - 2,
        "lines.linewidth": line_width,
        "lines.markersize": marker_size,
        "legend.frameon": True,
    })
