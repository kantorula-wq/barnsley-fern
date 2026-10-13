"""Модель фрактала «папоротник Барнсли» методом случайной итерации (IFS)."""

from __future__ import annotations

import copy
import random
from dataclasses import dataclass, field


@dataclass(frozen=True)
class AffineTransform:
    """Одно аффинное преобразование IFS.

    (x', y') = (a*x + b*y + e, c*x + d*y + f)
    """

    a: float
    b: float
    c: float
    d: float
    e: float
    f: float
    probability: float


# Классические коэффициенты Барнсли (четыре отображения).
CLASSIC_TRANSFORMS: tuple[AffineTransform, ...] = (
    AffineTransform(0.0, 0.0, 0.0, 0.16, 0.0, 0.0, 0.01),
    AffineTransform(0.85, 0.04, -0.04, 0.85, 0.0, 1.6, 0.85),
    AffineTransform(0.2, -0.26, 0.23, 0.22, 0.0, 1.6, 0.07),
    AffineTransform(-0.15, 0.28, 0.26, 0.24, 0.0, 0.44, 0.07),
)

PRESETS: dict[str, tuple[AffineTransform, ...]] = {
    "Классический папоротник": CLASSIC_TRANSFORMS,
    "Широкие листья": (
        AffineTransform(0.0, 0.0, 0.0, 0.16, 0.0, 0.0, 0.01),
        AffineTransform(0.85, 0.04, -0.04, 0.85, 0.0, 1.6, 0.83),
        AffineTransform(0.15, -0.32, 0.28, 0.20, 0.0, 1.6, 0.08),
        AffineTransform(-0.12, 0.34, 0.30, 0.22, 0.0, 0.44, 0.08),
    ),
    "Компактный": (
        AffineTransform(0.0, 0.0, 0.0, 0.12, 0.0, 0.0, 0.02),
        AffineTransform(0.80, 0.03, -0.03, 0.80, 0.0, 1.2, 0.86),
        AffineTransform(0.18, -0.20, 0.20, 0.18, 0.0, 1.2, 0.06),
        AffineTransform(-0.14, 0.22, 0.22, 0.20, 0.0, 0.36, 0.06),
    ),
    "Ветвистый куст": (
        AffineTransform(0.0, 0.0, 0.0, 0.18, 0.0, 0.0, 0.015),
        AffineTransform(0.82, 0.05, -0.05, 0.82, 0.0, 1.4, 0.80),
        AffineTransform(0.22, -0.30, 0.26, 0.24, 0.0, 1.4, 0.1025),
        AffineTransform(-0.18, 0.30, 0.28, 0.26, 0.0, 0.50, 0.1025),
    ),
}


@dataclass
class BarnsleyFernModel:
    """Интерактивное построение фрактала из точек.

    Алгоритм: выбирается одно из четырёх преобразований согласно вероятностям,
    к текущей точке (x, y) оно применяется, результат добавляется в облако точек
    после короткого «прогрева» (чтобы не рисовать начальные выбросы).

    Attributes:
        width: Ширина области рисования в пикселях.
        height: Высота области рисования в пикселях.
        leaf_spread: Множитель «размаха» боковых листочков (f3, f4).
        vertical_stretch: Множитель вертикального масштаба фигуры.
        stem_factor: Множитель стебля (f1 по оси y).
    """

    width: float
    height: float
    leaf_spread: float = 1.0
    vertical_stretch: float = 1.0
    stem_factor: float = 1.0
    preset_name: str = "Классический папоротник"
    points_per_tick: int = 400
    _base_transforms: tuple[AffineTransform, ...] = field(
        default_factory=lambda: copy.deepcopy(CLASSIC_TRANSFORMS),
        init=False,
        repr=False,
    )
    x: float = field(init=False, default=0.0)
    y: float = field(init=False, default=0.0)
    _iterations: int = field(init=False, default=0)
    points: list[tuple[float, float]] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        """Загружает пресет и сбрасывает итератор."""
        self.apply_preset(self.preset_name)

    def apply_preset(self, name: str) -> None:
        """Подставляет набор коэффициентов для выбранного типа «растения»."""
        if name not in PRESETS:
            name = "Классический папоротник"
        self.preset_name = name
        self._base_transforms = copy.deepcopy(PRESETS[name])
        self.reset(keep_params=True)

    def reset(self, keep_params: bool = False) -> None:
        """Очищает точки и возвращает итератор в начало."""
        if not keep_params:
            self.leaf_spread = 1.0
            self.vertical_stretch = 1.0
            self.stem_factor = 1.0
        self.x = 0.0
        self.y = 0.0
        self._iterations = 0
        self.points = []

    def step(self, count: int | None = None) -> None:
        """Добавляет count новых точек фрактала."""
        n = count if count is not None else self.points_per_tick
        transforms = self._effective_transforms()
        thresholds = self._cumulative_probabilities(transforms)

        for _ in range(n):
            t = self._pick_transform(transforms, thresholds)
            nx = t.a * self.x + t.b * self.y + t.e
            ny = t.c * self.x + t.d * self.y + t.f
            self.x, self.y = nx, ny
            self._iterations += 1
            if self._iterations <= 25:
                continue
            sx, sy = self._to_screen(self.x, self.y)
            self.points.append((sx, sy))

    def _effective_transforms(self) -> tuple[AffineTransform, ...]:
        """Строит преобразования с учётом интерактивных множителей."""
        result: list[AffineTransform] = []
        for index, t in enumerate(self._base_transforms):
            a, b, c, d, e, f = t.a, t.b, t.c, t.d, t.e, t.f
            if index == 0:
                d *= self.stem_factor
            elif index == 1:
                a *= 0.85 + 0.15 * self.vertical_stretch
                d *= 0.85 + 0.15 * self.vertical_stretch
                f *= self.vertical_stretch
            else:
                b *= self.leaf_spread
                c *= self.leaf_spread
                f *= self.vertical_stretch
            result.append(
                AffineTransform(a, b, c, d, e, f, t.probability)
            )
        return tuple(result)

    @staticmethod
    def _cumulative_probabilities(
        transforms: tuple[AffineTransform, ...],
    ) -> list[float]:
        total = sum(t.probability for t in transforms)
        acc = 0.0
        thresholds: list[float] = []
        for t in transforms:
            acc += t.probability / total
            thresholds.append(acc)
        return thresholds

    @staticmethod
    def _pick_transform(
        transforms: tuple[AffineTransform, ...],
        thresholds: list[float],
    ) -> AffineTransform:
        r = random.random()
        for transform, threshold in zip(transforms, thresholds):
            if r <= threshold:
                return transform
        return transforms[-1]

    def _to_screen(self, x: float, y: float) -> tuple[float, float]:
        """Переводит координаты IFS в пиксели холста."""
        # Типичные границы папоротника Барнсли.
        min_x, max_x = -2.7, 2.7
        min_y, max_y = 0.0, 10.0
        pad = 24.0
        sx = pad + (x - min_x) / (max_x - min_x) * (self.width - 2 * pad)
        sy = self.height - pad - (y - min_y) / (max_y - min_y) * (
            self.height - 2 * pad
        )
        return sx, sy
