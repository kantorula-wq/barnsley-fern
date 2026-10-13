"""Отрисовка облака точек фрактала на tkinter Canvas."""

from __future__ import annotations

import tkinter as tk

from src.models.animation_model import BarnsleyFernModel


class FernRenderer:
    """Рисует новые точки фрактала поверх чёрного фона."""

    POINT_COLOR = "#f5f5f5"
    POINT_SIZE = 1

    def __init__(self, canvas: tk.Canvas) -> None:
        """Сохраняет ссылку на холст.

        Args:
            canvas: Виджет Canvas для отрисовки.
        """
        self._canvas = canvas
        self._drawn_count = 0
        self._item_ids: list[int] = []

    def draw(self, model: BarnsleyFernModel) -> None:
        """Добавляет на холст точки, появившиеся с прошлого кадра.

        Args:
            model: Модель с накопленным списком координат.
        """
        new_points = model.points[self._drawn_count :]
        size = self.POINT_SIZE
        color = self.POINT_COLOR
        create = self._canvas.create_rectangle
        for x, y in new_points:
            item = create(x, y, x + size, y + size, fill=color, outline=color)
            self._item_ids.append(item)
        self._drawn_count = len(model.points)

    def clear(self) -> None:
        """Удаляет все нарисованные точки."""
        for item in self._item_ids:
            self._canvas.delete(item)
        self._item_ids.clear()
        self._drawn_count = 0
