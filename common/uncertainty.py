"""Small uncertainty-analysis helpers for CHM 3915 notebooks."""

from uncertainties import ufloat


def measured(value, uncertainty, tag=None):
    """Create a tagged uncertainties.ufloat value."""
    return ufloat(value, uncertainty, tag) if tag is not None else ufloat(value, uncertainty)


def format_uncertainty(value, decimal_places=None):
    """Format a ufloat as value +/- uncertainty."""
    if decimal_places is not None:
        template = "{:." + str(decimal_places) + "f}L"
        nominal, std_dev = float(value.nominal_value), float(value.std_dev)
        return template.format(nominal).replace("L", " +/- ") + (
            ("{:." + str(decimal_places) + "f}").format(std_dev)
        )
    return str(value)


def uncertainty_components(value):
    """Return uncertainty contributors sorted from largest to smallest."""
    components = value.error_components()
    return sorted(
        ((tag or "untagged", float(error)) for tag, error in components.items()),
        key=lambda item: item[1],
        reverse=True,
    )
