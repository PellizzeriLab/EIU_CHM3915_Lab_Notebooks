"""Significant-figure calculations based on the accompanying course rules.

Use strings for measured values so that notation such as ``"230"`` and
``"230."`` remains distinguishable. Exact counting numbers and conversion
factors can be supplied with :func:`exact`.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from re import fullmatch
from typing import Literal, SupportsFloat


NumberLike = str | int | float | Decimal | SupportsFloat
LogBase = NumberLike | Literal["e"]
_NUMBER_PATTERN = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"


@dataclass(frozen=True)
class SigFig:
    """A value plus the precision carried by its significant figures."""

    _value: Decimal
    _sig_figs: int | None
    _last_place: int | None
    _is_exact: bool = False

    @classmethod
    def measured(cls, value: NumberLike) -> "SigFig":
        text = str(value).strip()
        if not fullmatch(_NUMBER_PATTERN, text):
            raise ValueError(f"{value!r} is not a valid numeric string")

        try:
            number = Decimal(text)
        except InvalidOperation as exc:
            raise ValueError(f"{value!r} is not a valid numeric string") from exc

        mantissa, separator, exponent_text = text.lower().partition("e")
        exponent = int(exponent_text) if separator else 0
        mantissa = mantissa.lstrip("+-")
        integer, point, fraction = mantissa.partition(".")
        digits = integer + fraction
        first_nonzero = next(
            (index for index, digit in enumerate(digits) if digit != "0"), None
        )

        if first_nonzero is None:
            sig_figs = len(fraction) if point else 1
            last_place = exponent - len(fraction)
            return cls(number, sig_figs, last_place)

        if point:
            sig_figs = len(digits) - first_nonzero
        else:
            significant_end = digits.rstrip("0")
            sig_figs = len(significant_end) - first_nonzero

        last_place = number.adjusted() - sig_figs + 1
        return cls(number, sig_figs, last_place)

    @classmethod
    def exact(cls, value: NumberLike) -> "SigFig":
        try:
            number = Decimal(str(value))
        except InvalidOperation as exc:
            raise ValueError(f"{value!r} is not a valid exact number") from exc
        return cls(number, None, None, True)

    @property
    def value(self) -> Decimal:
        """Return the full, unrounded value used by subsequent calculations."""
        return self._value

    @property
    def significant_figures(self) -> int | None:
        """Return the carried significant-figure count, or None for exact."""
        return self._sig_figs

    @property
    def is_exact(self) -> bool:
        return self._is_exact

    @property
    def last_place(self) -> int | None:
        """Return the exponent of the last trusted decimal place."""
        return self._last_place

    @property
    def reported_value(self) -> Decimal:
        """Return the final value rounded according to the carried precision."""
        if self._is_exact:
            return self._value
        if self._last_place is None:
            raise RuntimeError("A measured value is missing its precision")
        quantum = Decimal(1).scaleb(self._last_place)
        with localcontext() as context:
            context.prec = max(50, len(self._value.as_tuple().digits) + 20)
            return self._value.quantize(quantum, rounding=ROUND_HALF_UP)

    @classmethod
    def from_precision(cls, value: Decimal, last_place: int) -> "SigFig":
        rounded = cls(value, 1, last_place).reported_value
        if rounded == 0:
            sig_figs = max(1, -last_place + 1)
        else:
            sig_figs = max(1, rounded.adjusted() - last_place + 1)
        return cls(value, sig_figs, last_place)

    @classmethod
    def from_sig_figs(cls, value: Decimal, sig_figs: int) -> "SigFig":
        if value == 0:
            last_place = 1 - sig_figs
        else:
            last_place = value.adjusted() - sig_figs + 1
        rounded = cls(value, sig_figs, last_place).reported_value
        if rounded != 0:
            last_place = rounded.adjusted() - sig_figs + 1
        return cls(value, sig_figs, last_place)

    @classmethod
    def coerce(cls, value: NumberLike | "SigFig") -> "SigFig":
        if isinstance(value, cls):
            return value
        if isinstance(value, int):
            return cls.exact(value)
        return cls.measured(value)

    def _additive(self, other: NumberLike | "SigFig", *, subtract: bool) -> "SigFig":
        rhs = self.coerce(other)
        with localcontext() as context:
            context.prec = max(
                50,
                len(self._value.as_tuple().digits)
                + len(rhs._value.as_tuple().digits)
                + 20,
            )
            result = self._value - rhs._value if subtract else self._value + rhs._value

        if self._is_exact and rhs._is_exact:
            return SigFig.exact(result)
        places = [
            place
            for place in (self._last_place, rhs._last_place)
            if place is not None
        ]
        return SigFig.from_precision(result, max(places))

    def __add__(self, other: NumberLike | "SigFig") -> "SigFig":
        return self._additive(other, subtract=False)

    def __radd__(self, other: NumberLike | "SigFig") -> "SigFig":
        return self.coerce(other).__add__(self)

    def __sub__(self, other: NumberLike | "SigFig") -> "SigFig":
        return self._additive(other, subtract=True)

    def __rsub__(self, other: NumberLike | "SigFig") -> "SigFig":
        return self.coerce(other).__sub__(self)

    def __mul__(self, other: NumberLike | "SigFig") -> "SigFig":
        rhs = self.coerce(other)
        with localcontext() as context:
            context.prec = max(
                50,
                len(self._value.as_tuple().digits)
                + len(rhs._value.as_tuple().digits)
                + 20,
            )
            result = self._value * rhs._value
        if self._is_exact and rhs._is_exact:
            return SigFig.exact(result)
        sig_figs = min(
            count
            for count in (self._sig_figs, rhs._sig_figs)
            if count is not None
        )
        return SigFig.from_sig_figs(result, sig_figs)

    def __rmul__(self, other: NumberLike | "SigFig") -> "SigFig":
        return self.__mul__(other)

    def __truediv__(self, other: NumberLike | "SigFig") -> "SigFig":
        rhs = self.coerce(other)
        if rhs._value == 0:
            raise ZeroDivisionError("division by zero")
        with localcontext() as context:
            context.prec = max(
                50,
                len(self._value.as_tuple().digits)
                + len(rhs._value.as_tuple().digits)
                + 20,
            )
            result = self._value / rhs._value
        if self._is_exact and rhs._is_exact:
            return SigFig.exact(result)
        sig_figs = min(
            count
            for count in (self._sig_figs, rhs._sig_figs)
            if count is not None
        )
        return SigFig.from_sig_figs(result, sig_figs)

    def __rtruediv__(self, other: NumberLike | "SigFig") -> "SigFig":
        return self.coerce(other).__truediv__(self)

    def __neg__(self) -> "SigFig":
        return SigFig(-self._value, self._sig_figs, self._last_place, self._is_exact)

    def __pos__(self) -> "SigFig":
        return self

    def __lt__(self, other: NumberLike | "SigFig") -> bool:
        return self._value < self.coerce(other)._value

    def __le__(self, other: NumberLike | "SigFig") -> bool:
        return self._value <= self.coerce(other)._value

    def __gt__(self, other: NumberLike | "SigFig") -> bool:
        return self._value > self.coerce(other)._value

    def __ge__(self, other: NumberLike | "SigFig") -> bool:
        return self._value >= self.coerce(other)._value

    def __float__(self) -> float:
        return float(self._value)

    def __pow__(self, exponent: NumberLike | "SigFig") -> "SigFig":
        rhs = self.coerce(exponent)
        if rhs._value != rhs._value.to_integral_value():
            raise ValueError("SigFig exponentiation currently requires an integer exponent")
        integer_exponent = int(rhs._value)
        with localcontext() as context:
            context.prec = 50
            result = self._value**integer_exponent
        if self._is_exact and rhs._is_exact:
            return SigFig.exact(result)
        sig_figs = min(
            count
            for count in (self._sig_figs, rhs._sig_figs)
            if count is not None
        )
        return SigFig.from_sig_figs(result, sig_figs)

    def __str__(self) -> str:
        if self._is_exact:
            return str(self._value)

        rounded = self.reported_value
        if rounded == 0:
            return f"{rounded:.{-min(self._last_place or 0, 0)}f}"

        if self._last_place is None or self._sig_figs is None:
            return str(rounded)

        adjusted = rounded.adjusted()
        if self._last_place > 0 or adjusted >= 12 or adjusted <= -4:
            with localcontext() as context:
                context.prec = max(50, self._sig_figs + 10)
                mantissa = rounded.scaleb(-adjusted)
                return f"{mantissa:.{max(self._sig_figs - 1, 0)}f}e{adjusted:+d}"

        decimal_places = max(-self._last_place, 0)
        text = f"{rounded:.{decimal_places}f}"
        if self._last_place == 0:
            text += "."
        return text

    def __repr__(self) -> str:
        if self._is_exact:
            return f"SigFig.exact({self._value!s})"
        return (
            f"SigFig(value={str(self)}, significant_figures="
            f"{self._sig_figs}, unrounded={self._value!s})"
        )


def measured(value: NumberLike) -> SigFig:
    """Create an inexact measured value, preserving the supplied notation."""
    return SigFig.measured(value)


def exact(value: NumberLike) -> SigFig:
    """Create an exact value that never limits significant figures."""
    return SigFig.exact(value)


def count_significant_figures(value: NumberLike, *, exact_value: bool = False) -> int | None:
    """Count significant figures, returning None for an exact value."""
    if exact_value:
        return None
    return SigFig.measured(value).significant_figures


def round_significant_figures(value: NumberLike, figures: int) -> str:
    """Round a value to a requested positive number of significant figures."""
    if type(figures) is not int or figures < 1:
        raise ValueError("figures must be a positive integer")
    number = Decimal(str(value))
    return str(SigFig.from_sig_figs(number, figures))


def sqrt(value: NumberLike | SigFig) -> SigFig:
    """Return a square root carrying one more significant figure than the input."""
    number = SigFig.coerce(value)
    if number.value < 0:
        raise ValueError("cannot take the square root of a negative value")
    with localcontext() as context:
        context.prec = 50
        result = number.value.sqrt()
    if number.is_exact:
        return SigFig.exact(result)
    sig_figs = number.significant_figures
    if sig_figs is None:
        raise RuntimeError("A measured value is missing its significant-figure count")
    return SigFig.from_sig_figs(result, sig_figs + 1)


def _log_base(base: LogBase) -> Decimal:
    if isinstance(base, str) and base.lower() == "e":
        with localcontext() as context:
            context.prec = 50
            return Decimal(1).exp()
    return SigFig.coerce(base).value


def log(value: NumberLike | SigFig, base: LogBase = 10) -> SigFig:
    """Take a logarithm; its decimal places equal the input's significant figures."""
    number = SigFig.coerce(value)
    natural_log = isinstance(base, str) and base.lower() == "e"
    logarithm_base = _log_base(base)
    if number.value <= 0 or logarithm_base <= 0 or logarithm_base == 1:
        raise ValueError("logarithm arguments must be positive and base cannot be 1")
    with localcontext() as context:
        context.prec = 50
        result = (
            number.value.ln()
            if natural_log
            else number.value.ln() / logarithm_base.ln()
        )
    if number.is_exact:
        return SigFig.exact(result)
    sig_figs = number.significant_figures
    if sig_figs is None:
        raise RuntimeError("A measured value is missing its significant-figure count")
    return SigFig.from_precision(result, -sig_figs)


def ln(value: NumberLike | SigFig) -> SigFig:
    """Return the natural logarithm using the logarithm significant-figure rule."""
    return log(value, "e")


def antilog(value: NumberLike | SigFig, base: LogBase = 10) -> SigFig:
    """Raise a base to a logarithm, using its decimal places as output sig figs."""
    logarithm = SigFig.coerce(value)
    logarithm_base = _log_base(base)
    if logarithm_base <= 0 or logarithm_base == 1:
        raise ValueError("antilogarithm base must be positive and cannot be 1")
    with localcontext() as context:
        context.prec = 50
        result = (logarithm_base.ln() * logarithm.value).exp()
    if logarithm.is_exact:
        return SigFig.exact(result)
    last_place = logarithm.last_place
    if last_place is None:
        raise RuntimeError("A measured exponent is missing its decimal-place precision")
    decimal_places = max(-last_place, 0)
    if decimal_places == 0:
        raise ValueError("an inexact antilog exponent must have decimal places")
    return SigFig.from_sig_figs(result, decimal_places)


def exp(value: NumberLike | SigFig) -> SigFig:
    """Return e raised to a value using the antilog significant-figure rule."""
    return antilog(value, "e")

