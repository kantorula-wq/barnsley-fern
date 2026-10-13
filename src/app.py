"""Главное окно и цикл построения фрактала."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.models.animation_model import PRESETS, BarnsleyFernModel
from src.renderers.renderer import FernRenderer
from src.widgets.controls import ControlPanel


class App:
    """Окно с холстом, панелью параметров IFS и таймером."""

    CANVAS_SIZE = 520
    TICK_MS = 40

    def __init__(self) -> None:
        """Инициализирует модель, интерфейс и цикл обновления."""
        self._root = tk.Tk()
        self._root.title("Папоротник Барнсли — Кантор Ульяна")
        self._root.minsize(560, 720)

        size = float(self.CANVAS_SIZE)
        self._model = BarnsleyFernModel(width=size, height=size)
        self._paused = False
        self._after_id: str | None = None

        self._build_ui()
        self._bind_keys()
        self._schedule_tick()

    def _build_ui(self) -> None:
        """Собирает холст и панель управления."""
        main = ttk.Frame(self._root, padding=8)
        main.pack(fill=tk.BOTH, expand=True)

        canvas_frame = ttk.Frame(main)
        canvas_frame.pack()

        self._canvas = tk.Canvas(
            canvas_frame,
            width=self.CANVAS_SIZE,
            height=self.CANVAS_SIZE,
            bg="#000000",
            highlightthickness=1,
            highlightbackground="#444",
        )
        self._canvas.pack()

        self._renderer = FernRenderer(self._canvas)

        self._controls = ControlPanel(
            main,
            preset_names=list(PRESETS.keys()),
            on_preset_change=self._set_preset,
            on_leaf_spread_change=self._set_leaf_spread,
            on_vertical_stretch_change=self._set_vertical_stretch,
            on_stem_factor_change=self._set_stem_factor,
            on_speed_change=self._set_speed,
            on_reset=self._reset,
            on_toggle_pause=self._toggle_pause,
        )
        self._controls.pack(fill=tk.X, pady=(8, 0))

    def _bind_keys(self) -> None:
        """Space — пауза, R — сброс."""
        self._root.bind("<space>", lambda _e: self._toggle_pause())
        self._root.bind("<r>", lambda _e: self._reset())
        self._root.bind("<R>", lambda _e: self._reset())

    def _set_preset(self, name: str) -> None:
        self._model.apply_preset(name)
        self._renderer.clear()

    def _set_leaf_spread(self, value: float) -> None:
        self._model.leaf_spread = value

    def _set_vertical_stretch(self, value: float) -> None:
        self._model.vertical_stretch = value

    def _set_stem_factor(self, value: float) -> None:
        self._model.stem_factor = value

    def _set_speed(self, value: int) -> None:
        self._model.points_per_tick = value

    def _reset(self) -> None:
        self._model.reset(keep_params=True)
        self._renderer.clear()

    def _toggle_pause(self) -> None:
        self._paused = not self._paused
        self._controls.set_paused(self._paused)

    def _schedule_tick(self) -> None:
        self._after_id = self._root.after(self.TICK_MS, self._on_tick)

    def _on_tick(self) -> None:
        if not self._paused:
            self._model.step()
            self._renderer.draw(self._model)
        self._schedule_tick()

    def run(self) -> None:
        """Запускает главный цикл tkinter."""
        self._root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._root.mainloop()

    def _on_close(self) -> None:
        if self._after_id is not None:
            self._root.after_cancel(self._after_id)
        self._root.destroy()
