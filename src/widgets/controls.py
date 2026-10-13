"""Панель управления параметрами IFS и пресетами."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from src.models.animation_model import PRESETS


class ControlPanel(ttk.Frame):
    """Слайдеры, выбор пресета и кнопки управления симуляцией."""

    def __init__(
        self,
        master: tk.Misc,
        preset_names: list[str],
        on_preset_change: Callable[[str], None],
        on_leaf_spread_change: Callable[[float], None],
        on_vertical_stretch_change: Callable[[float], None],
        on_stem_factor_change: Callable[[float], None],
        on_speed_change: Callable[[int], None],
        on_reset: Callable[[], None],
        on_toggle_pause: Callable[[], None],
        **kwargs: object,
    ) -> None:
        """Создаёт элементы управления.

        Args:
            master: Родительский виджет.
            preset_names: Список названий пресетов «растений».
            on_preset_change: Смена набора коэффициентов.
            on_leaf_spread_change: Множитель боковых листьев.
            on_vertical_stretch_change: Вертикальный масштаб.
            on_stem_factor_change: Множитель стебля.
            on_speed_change: Число точек за кадр.
            on_reset: Сброс построения.
            on_toggle_pause: Пауза / продолжение.
        """
        super().__init__(master, **kwargs)
        self._on_toggle_pause = on_toggle_pause
        self._on_preset_change = on_preset_change
        self._pause_button: ttk.Button

        row0 = ttk.Frame(self)
        row0.pack(fill=tk.X, pady=4)
        ttk.Label(row0, text="Вид растения", width=22).pack(side=tk.LEFT)
        self._preset_var = tk.StringVar(value=preset_names[0])
        combo = ttk.Combobox(
            row0,
            textvariable=self._preset_var,
            values=preset_names,
            state="readonly",
            width=28,
        )
        combo.pack(side=tk.LEFT, padx=4)
        combo.bind("<<ComboboxSelected>>", self._handle_preset)

        self._build_slider(
            "Размах листьев",
            0.5,
            1.8,
            1.0,
            on_leaf_spread_change,
        )
        self._build_slider(
            "Высота (масштаб)",
            0.6,
            1.4,
            1.0,
            on_vertical_stretch_change,
        )
        self._build_slider(
            "Стебель",
            0.5,
            1.5,
            1.0,
            on_stem_factor_change,
        )
        self._build_int_slider(
            "Точек за кадр",
            100,
            1200,
            400,
            on_speed_change,
        )

        button_row = ttk.Frame(self)
        button_row.pack(fill=tk.X, pady=8)
        ttk.Button(button_row, text="Сброс", command=on_reset).pack(
            side=tk.LEFT, padx=4
        )
        self._pause_button = ttk.Button(
            button_row,
            text="Пауза",
            command=self._handle_pause_click,
        )
        self._pause_button.pack(side=tk.LEFT, padx=4)

    def set_paused(self, paused: bool) -> None:
        """Обновляет подпись кнопки паузы."""
        self._pause_button.configure(text="Продолжить" if paused else "Пауза")

    def set_preset_name(self, name: str) -> None:
        """Синхронизирует комбобокс с моделью."""
        if name in PRESETS:
            self._preset_var.set(name)

    def _handle_preset(self, _event: object) -> None:
        self._on_preset_change(self._preset_var.get())

    def _build_slider(
        self,
        label: str,
        low: float,
        high: float,
        initial: float,
        callback: Callable[[float], None],
    ) -> None:
        row = ttk.Frame(self)
        row.pack(fill=tk.X, pady=4)
        ttk.Label(row, text=label, width=22).pack(side=tk.LEFT)
        var = tk.DoubleVar(value=initial)
        scale = ttk.Scale(
            row,
            from_=low,
            to=high,
            variable=var,
            orient=tk.HORIZONTAL,
            command=lambda _: callback(var.get()),
        )
        scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        ttk.Label(row, textvariable=var, width=5).pack(side=tk.LEFT)

    def _build_int_slider(
        self,
        label: str,
        low: int,
        high: int,
        initial: int,
        callback: Callable[[int], None],
    ) -> None:
        row = ttk.Frame(self)
        row.pack(fill=tk.X, pady=4)
        ttk.Label(row, text=label, width=22).pack(side=tk.LEFT)
        var = tk.IntVar(value=initial)
        scale = ttk.Scale(
            row,
            from_=low,
            to=high,
            variable=var,
            orient=tk.HORIZONTAL,
            command=lambda _: callback(int(var.get())),
        )
        scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        ttk.Label(row, textvariable=var, width=5).pack(side=tk.LEFT)

    def _handle_pause_click(self) -> None:
        self._on_toggle_pause()
