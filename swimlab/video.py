"""Шаг 1: чтение видео и его технических параметров.

Модуль намеренно ничего не знает про плавание — это просто надёжный
источник кадров с честными таймкодами для всех последующих шагов.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterator, Optional

import cv2
import numpy as np


class VideoError(RuntimeError):
    """Видео не открылось или непригодно для анализа."""


def _fourcc_to_str(value: float) -> str:
    code = int(value)
    if code <= 0:
        return "?"
    chars = [chr((code >> (8 * i)) & 0xFF) for i in range(4)]
    text = "".join(chars).strip()
    return text if text.isprintable() else "?"


@dataclass
class VideoInfo:
    """Технические параметры видеофайла."""

    path: str
    size_mb: float
    width: int
    height: int
    fps_meta: float
    frame_count_meta: int
    fourcc: str
    rotation: int

    # Заполняется только при полном проходе (verify=True).
    frame_count_real: Optional[int] = None
    duration_timestamps: Optional[float] = None
    fps_effective: Optional[float] = None
    frame_interval_ms_median: Optional[float] = None
    frame_interval_ms_min: Optional[float] = None
    frame_interval_ms_max: Optional[float] = None
    timestamps_usable: Optional[bool] = None

    @property
    def duration_meta(self) -> float:
        """Длительность по метаданным, сек."""
        if self.fps_meta > 0 and self.frame_count_meta > 0:
            return self.frame_count_meta / self.fps_meta
        return 0.0

    @property
    def fps(self) -> float:
        """Частота кадров, которой стоит доверять при расчёте времени."""
        if self.fps_effective and self.fps_effective > 0:
            return self.fps_effective
        return self.fps_meta

    @property
    def frame_count(self) -> int:
        if self.frame_count_real is not None:
            return self.frame_count_real
        return self.frame_count_meta

    @property
    def duration(self) -> float:
        if self.duration_timestamps:
            return self.duration_timestamps
        return self.duration_meta

    @property
    def is_portrait(self) -> bool:
        return self.height > self.width

    def time_of_frame(self, index: int) -> float:
        """Момент времени кадра в секундах (по эффективному FPS)."""
        fps = self.fps
        if fps <= 0:
            raise VideoError("Неизвестный FPS — время кадра посчитать нельзя")
        return index / fps

    def to_dict(self) -> dict:
        data = asdict(self)
        data["duration_meta"] = round(self.duration_meta, 3)
        data["duration"] = round(self.duration, 3)
        data["fps_used"] = round(self.fps, 4)
        return data

    def warnings(self) -> list[str]:
        """Проблемы, которые испортят измерение времени на следующих шагах."""
        issues: list[str] = []

        if self.fps_meta <= 0:
            issues.append("FPS в метаданных нулевой или неизвестен.")
        elif self.fps_meta < 25:
            issues.append(
                f"Низкий FPS ({self.fps_meta:.1f}). Шаг дискретизации времени "
                f"{1000 / self.fps_meta:.0f} мс — это предел точности сплитов, "
                "а фаза гребка может пропускаться. Желательно снимать от 60 к/с."
            )

        if (
            self.frame_count_real is not None
            and self.frame_count_meta > 0
            and abs(self.frame_count_real - self.frame_count_meta) > 1
        ):
            issues.append(
                f"Метаданные обещают {self.frame_count_meta} кадров, "
                f"реально декодируется {self.frame_count_real}. "
                "Считать время как индекс/FPS по метаданным нельзя."
            )

        if self.timestamps_usable is False:
            issues.append(
                "Таймкоды кадров нечитаемы — время считается по индексу и FPS."
            )
        elif (
            self.frame_interval_ms_median
            and self.frame_interval_ms_max
            and self.frame_interval_ms_max > self.frame_interval_ms_median * 2.5
        ):
            issues.append(
                f"Переменный интервал между кадрами (медиана "
                f"{self.frame_interval_ms_median:.1f} мс, максимум "
                f"{self.frame_interval_ms_max:.1f} мс) — похоже на VFR-запись "
                "с телефона. Время нужно брать из таймкодов, а не из индекса."
            )

        if self.rotation:
            issues.append(
                f"У файла флаг поворота {self.rotation}°. "
                "Проверьте, что кадр на сохранённом превью не лежит на боку."
            )

        if self.is_portrait:
            issues.append(
                "Вертикальный кадр. Для дистанции 25 м вдоль бортика "
                "горизонтальная съёмка даёт заметно больше полезных пикселей."
            )

        if self.duration and self.duration < 8:
            issues.append(
                f"Длительность {self.duration:.1f} с — короче правдоподобного "
                "заплыва на 25 м. Убедитесь, что в файле весь заплыв целиком."
            )

        return issues


def probe(path: str | os.PathLike, verify: bool = True, max_verify_frames: int = 20000) -> VideoInfo:
    """Прочитать параметры видео.

    verify=True делает полный проход декодером: метаданные MP4 регулярно врут
    о числе кадров, а для замера сплитов это критично.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise VideoError(f"Файл не найден: {file_path}")
    if file_path.is_dir():
        raise VideoError(f"Это папка, а не видеофайл: {file_path}")

    cap = cv2.VideoCapture(str(file_path))
    if not cap.isOpened():
        raise VideoError(
            f"OpenCV не смог открыть {file_path}. "
            "Файл повреждён либо кодек не поддерживается."
        )

    try:
        info = VideoInfo(
            path=str(file_path.resolve()),
            size_mb=round(file_path.stat().st_size / (1024 * 1024), 2),
            width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            fps_meta=float(cap.get(cv2.CAP_PROP_FPS) or 0.0),
            frame_count_meta=int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0),
            fourcc=_fourcc_to_str(cap.get(cv2.CAP_PROP_FOURCC)),
            rotation=int(cap.get(cv2.CAP_PROP_ORIENTATION_META) or 0),
        )

        if info.width <= 0 or info.height <= 0:
            raise VideoError(
                f"Нулевое разрешение у {file_path} — файл не является видео."
            )

        if verify:
            _verify_by_decoding(cap, info, max_verify_frames)
    finally:
        cap.release()

    return info


def _verify_by_decoding(cap: cv2.VideoCapture, info: VideoInfo, limit: int) -> None:
    """Пройти файл целиком, посчитать кадры и собрать реальные таймкоды."""
    timestamps: list[float] = []
    count = 0

    while count < limit:
        ok = cap.grab()
        if not ok:
            break
        timestamps.append(float(cap.get(cv2.CAP_PROP_POS_MSEC)))
        count += 1

    info.frame_count_real = count

    # Таймкоды считаем пригодными, только если они строго растут.
    stamps = np.asarray(timestamps, dtype=float)
    usable = (
        stamps.size > 2
        and np.all(np.isfinite(stamps))
        and stamps[-1] > 0
        and np.all(np.diff(stamps) >= 0)
        and np.count_nonzero(np.diff(stamps)) > stamps.size * 0.5
    )
    info.timestamps_usable = bool(usable)

    if usable:
        deltas = np.diff(stamps)
        positive = deltas[deltas > 0]
        info.frame_interval_ms_median = round(float(np.median(positive)), 3)
        info.frame_interval_ms_min = round(float(positive.min()), 3)
        info.frame_interval_ms_max = round(float(positive.max()), 3)

        # Длительность последнего кадра метки не имеет — добавляем один интервал.
        info.duration_timestamps = round(
            (stamps[-1] + float(np.median(positive))) / 1000.0, 4
        )
        if info.duration_timestamps > 0:
            info.fps_effective = round(count / info.duration_timestamps, 4)
    elif info.fps_meta > 0 and count > 0:
        info.duration_timestamps = round(count / info.fps_meta, 4)
        info.fps_effective = info.fps_meta


@dataclass
class Frame:
    """Кадр вместе с честным моментом времени."""

    index: int
    time: float
    image: np.ndarray


class VideoSource:
    """Итератор по кадрам. Используется всеми последующими шагами."""

    def __init__(self, path: str | os.PathLike, info: Optional[VideoInfo] = None):
        self.path = str(path)
        self.info = info or probe(self.path, verify=False)
        self._cap: Optional[cv2.VideoCapture] = None

    def __enter__(self) -> "VideoSource":
        self._cap = cv2.VideoCapture(self.path)
        if not self._cap.isOpened():
            raise VideoError(f"Не удалось открыть {self.path}")
        return self

    def __exit__(self, *exc) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def frames(self, start: int = 0, stop: Optional[int] = None) -> Iterator[Frame]:
        """Выдать кадры от start до stop.

        Время берётся из таймкодов, если они пригодны, иначе из индекса и FPS —
        так VFR-запись с телефона не сдвигает сплиты.
        """
        if self._cap is None:
            raise VideoError("VideoSource нужно использовать через with")

        if start:
            self._cap.set(cv2.CAP_PROP_POS_FRAMES, start)

        use_stamps = bool(self.info.timestamps_usable)
        fps = self.info.fps
        index = start

        while stop is None or index < stop:
            pos_ms = float(self._cap.get(cv2.CAP_PROP_POS_MSEC))
            ok, image = self._cap.read()
            if not ok:
                break

            if use_stamps and math.isfinite(pos_ms) and pos_ms >= 0:
                moment = pos_ms / 1000.0
            elif fps > 0:
                moment = index / fps
            else:
                raise VideoError("Нет ни таймкодов, ни FPS — время неизвестно")

            yield Frame(index=index, time=moment, image=image)
            index += 1

    def read_frame(self, index: int) -> np.ndarray:
        """Достать один кадр по номеру — для калибровки и выбора пловца."""
        if self._cap is None:
            raise VideoError("VideoSource нужно использовать через with")
        self._cap.set(cv2.CAP_PROP_POS_FRAMES, index)
        ok, image = self._cap.read()
        if not ok:
            raise VideoError(f"Кадр {index} не читается")
        return image


def save_preview(path: str | os.PathLike, info: VideoInfo, out_dir: str | os.PathLike,
                 count: int = 3) -> list[str]:
    """Сохранить несколько кадров, чтобы глазами проверить ракурс и разметку."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    total = info.frame_count
    if total <= 0:
        raise VideoError("Неизвестно число кадров — превью не сохранить")

    positions = [int(total * f) for f in np.linspace(0.02, 0.9, count)]
    saved: list[str] = []

    with VideoSource(path, info) as source:
        for pos in positions:
            image = source.read_frame(min(pos, total - 1))
            target = out / f"preview_{pos:06d}.jpg"
            cv2.imwrite(str(target), image)
            saved.append(str(target))

    return saved
