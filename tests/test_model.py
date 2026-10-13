"""Тесты модели папоротника Барнсли."""

import unittest
from unittest.mock import patch

from src.models.animation_model import BarnsleyFernModel, CLASSIC_TRANSFORMS


class BarnsleyFernModelTests(unittest.TestCase):
    """Проверки IFS и преобразования координат."""

    def test_starts_without_points(self) -> None:
        model = BarnsleyFernModel(width=400.0, height=400.0)
        self.assertEqual(model.points, [])

    def test_reset_clears_points(self) -> None:
        model = BarnsleyFernModel(width=400.0, height=400.0, points_per_tick=50)
        with patch("src.models.animation_model.random.random", return_value=0.5):
            model.step(100)
        self.assertGreater(len(model.points), 0)
        model.reset(keep_params=True)
        self.assertEqual(model.points, [])

    def test_screen_mapping_inside_canvas(self) -> None:
        model = BarnsleyFernModel(width=200.0, height=300.0)
        sx, sy = model._to_screen(0.0, 5.0)
        self.assertGreaterEqual(sx, 0.0)
        self.assertLessEqual(sx, 200.0)
        self.assertGreaterEqual(sy, 0.0)
        self.assertLessEqual(sy, 300.0)

    def test_preset_changes_transform_count(self) -> None:
        model = BarnsleyFernModel(width=400.0, height=400.0)
        model.apply_preset("Компактный")
        self.assertEqual(model.preset_name, "Компактный")
        self.assertEqual(len(model._base_transforms), len(CLASSIC_TRANSFORMS))

    def test_affine_step_with_fixed_random(self) -> None:
        model = BarnsleyFernModel(width=400.0, height=400.0)
        model.x, model.y = 1.0, 1.0
        with patch("src.models.animation_model.random.random", return_value=0.0):
            t0 = CLASSIC_TRANSFORMS[0]
            nx = t0.a * model.x + t0.b * model.y + t0.e
            ny = t0.c * model.x + t0.d * model.y + t0.f
        with patch("src.models.animation_model.random.random", return_value=0.0):
            model.step(1)
        self.assertAlmostEqual(model.x, nx, places=9)
        self.assertAlmostEqual(model.y, ny, places=9)


if __name__ == "__main__":
    unittest.main()
