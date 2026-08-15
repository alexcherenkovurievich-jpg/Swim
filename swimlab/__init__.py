"""Инструменты анализа видео заплыва на 25 метров."""

from .video import Frame, VideoError, VideoInfo, VideoSource, probe, save_preview

__all__ = [
    "Frame",
    "VideoError",
    "VideoInfo",
    "VideoSource",
    "probe",
    "save_preview",
]
