from datetime import date

import matplotlib.pyplot as plt
import numpy as np
import pytest

from mpl_lego.labels import (
    add_significance_bracket_inplot,
    add_significance_label,
    apply_subplot_labels,
    bold_text,
    fix_labels_for_tex_style,
)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("one_label", "one label"),
        (["one_label", "two_labels"], ["one label", "two labels"]),
    ],
)
def test_fix_labels_for_tex_style(text, expected):
    assert fix_labels_for_tex_style(text) == expected


def test_fix_labels_for_tex_style_rejects_other_types():
    with pytest.raises(ValueError, match="string or list"):
        fix_labels_for_tex_style(("a", "b"))


def test_bold_text_warns_and_returns_input_without_latex():
    with (
        plt.rc_context({"text.usetex": False}),
        pytest.warns(RuntimeWarning, match="LaTeX style is not turned on"),
    ):
        assert bold_text("label") == "label"


def test_bold_text_formats_strings_and_arrays_with_latex_enabled():
    with plt.rc_context({"text.usetex": True}):
        assert bold_text("first\nsecond") == "\\textbf{first}\n\\textbf{second}"
        assert bold_text(np.array(["a", "b"])) == ["\\textbf{a}", "\\textbf{b}"]


def test_apply_subplot_labels_flattens_axes_and_uses_uppercase():
    _, axes = plt.subplots(2, 2)

    result = apply_subplot_labels(axes, case="upper")

    assert list(result) == list(axes.ravel())
    assert [axis.texts[0].get_text() for axis in result] == ["A", "B", "C", "D"]


@pytest.mark.parametrize(
    ("which", "outside", "expected_label_position", "expected_alignment"),
    [
        ("top", lambda line: min(line.get_ydata()) > 1, (2, 1.06), ("center", "bottom")),
        ("bottom", lambda line: max(line.get_ydata()) < 0, (2, -0.06), ("center", "top")),
        ("left", lambda line: max(line.get_xdata()) < 0, (-0.06, 2), ("right", "center")),
        ("right", lambda line: min(line.get_xdata()) > 1, (1.06, 2), ("left", "center")),
    ],
)
def test_add_significance_label_uses_requested_side(
    which, outside, expected_label_position, expected_alignment
):
    _, ax = plt.subplots()

    result = add_significance_label(ax, (1, 3), label="*", which=which)

    assert result is ax
    assert len(ax.lines) == 3
    assert all(outside(line) for line in ax.lines)
    label = ax.texts[0]
    assert label.get_text() == "*"
    assert label.get_position() == pytest.approx(expected_label_position)
    assert (label.get_ha(), label.get_va()) == expected_alignment


@pytest.mark.parametrize("which", ["top", "bottom", "left", "right"])
def test_add_significance_label_accepts_dates_without_label(which):
    _, ax = plt.subplots()

    add_significance_label(ax, (date(2026, 1, 1), date(2026, 1, 3)), which=which)

    assert len(ax.lines) == 3
    assert not ax.texts


@pytest.mark.parametrize(
    ("direction", "expected_spine", "expected_alignment"),
    [("up", 6.0, "bottom"), ("down", 4.0, "top")],
)
def test_add_significance_bracket_inplot(direction, expected_spine, expected_alignment):
    _, ax = plt.subplots()
    ax.set_ylim(0, 10)

    result = add_significance_bracket_inplot(
        ax,
        1,
        3,
        y=5,
        h=1,
        label="p < .05",
        direction=direction,
        text_offset=0.5,
    )

    assert result is ax
    assert len(ax.lines) == 3
    assert ax.lines[-1].get_ydata() == pytest.approx([expected_spine, expected_spine])
    assert ax.texts[0].get_verticalalignment() == expected_alignment
