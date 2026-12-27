import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize

from mpl_lego.colorbar import append_colorbar_to_axis, scale_values_to_cmap


def test_scale_values_to_cmap_spans_colormap_when_minimum_is_zero():
    values = np.array([0.0, 1.0, 2.0])
    colors = scale_values_to_cmap(values, "viridis")
    cmap = plt.get_cmap("viridis")

    assert colors[0] == pytest.approx(cmap(0.0))
    assert colors[-1] == pytest.approx(cmap(1.0))


@pytest.mark.parametrize(
    ("values", "middle"),
    [
        ([10.0, 15.0, 20.0], 0.5),
        ([-20.0, -15.0, -10.0], 0.5),
        ([-1.0, 0.0, 3.0], 0.25),
        (np.array([-100, 0, 100], dtype=np.int8), 0.5),
    ],
)
def test_scale_values_to_cmap_spans_colormap_for_nonzero_minimum(values, middle):
    colors = scale_values_to_cmap(np.array(values), "viridis")
    cmap = plt.get_cmap("viridis")

    expected = [cmap(0.0), cmap(int(255 * middle)), cmap(1.0)]
    assert colors == pytest.approx(np.array(expected))


@pytest.mark.filterwarnings("error")
@pytest.mark.parametrize("value", [-5.0, 0.0, 5.0])
def test_scale_values_to_cmap_uses_lowest_color_for_constant_values(value):
    colors = scale_values_to_cmap(np.full(3, value), "viridis")

    assert colors == pytest.approx(np.tile(plt.get_cmap("viridis")(0.0), (3, 1)))


def test_scale_values_to_cmap_keeps_mask_of_constant_values():
    values = np.ma.array([5.0, 5.0, 9.0], mask=[False, False, True])

    assert scale_values_to_cmap(values, "viridis")[:, 3].tolist() == [1.0, 1.0, 0.0]


def test_append_colorbar_to_axis_returns_colorbar_and_axis():
    _, ax = plt.subplots()
    mappable = ScalarMappable(norm=Normalize(0, 1), cmap="viridis")

    colorbar, colorbar_axis = append_colorbar_to_axis(ax, mappable)

    assert colorbar.ax is colorbar_axis
    assert colorbar_axis in ax.get_figure().axes
