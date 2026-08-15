#!/usr/bin/env python3
"""CLI анализа видео заплыва на 25 метров.

Готово: шаг 1 — загрузчик видео.
Дальше: трекинг пловца, калибровка в метры, сплиты, скорость, гребки, отчёт.
"""

from __future__ import annotations

import argparse
import json
import sys

from swimlab.video import VideoError, VideoInfo, probe, save_preview


def _line(label: str, value: str) -> str:
    return f"  {label:.<34} {value}"


def print_info(info: VideoInfo) -> None:
    print(f"\nФайл: {info.path}")
    print(f"Размер: {info.size_mb} МБ\n")

    print("Параметры видео")
    print(_line("Разрешение", f"{info.width} x {info.height}"
                              f"{'  (вертикальное)' if info.is_portrait else ''}"))
    print(_line("Кодек", info.fourcc))
    print(_line("FPS (метаданные)", f"{info.fps_meta:.3f}"))

    if info.fps_effective is not None:
        print(_line("FPS (замерен по файлу)", f"{info.fps_effective:.3f}"))
    print(_line("Кадров (метаданные)", str(info.frame_count_meta)))
    if info.frame_count_real is not None:
        print(_line("Кадров (реально прочитано)", str(info.frame_count_real)))

    print(_line("Длительность", f"{info.duration:.3f} с"))

    if info.frame_interval_ms_median is not None:
        print(_line(
            "Интервал между кадрами",
            f"медиана {info.frame_interval_ms_median:.1f} мс, "
            f"от {info.frame_interval_ms_min:.1f} до {info.frame_interval_ms_max:.1f} мс",
        ))

    fps = info.fps
    if fps > 0:
        print(f"\nПотолок точности времени: {1000 / fps:.1f} мс на кадр.")
        print("Это нижняя граница ошибки сплитов — калибровка добавит свою сверху.")

    issues = info.warnings()
    if issues:
        print("\nНа что обратить внимание:")
        for issue in issues:
            print(f"  ! {issue}")
    else:
        print("\nПретензий к файлу нет — для замера времени пригоден.")


def cmd_info(args: argparse.Namespace) -> int:
    info = probe(args.video, verify=not args.no_verify)
    print_info(info)

    if args.preview:
        saved = save_preview(args.video, info, args.preview_dir)
        print("\nПревью-кадры (посмотрите на ракурс и разметку):")
        for path in saved:
            print(f"  {path}")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(info.to_dict(), handle, ensure_ascii=False, indent=2)
        print(f"\nJSON сохранён: {args.json}")

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="analyze.py",
        description="Анализ видео заплыва на 25 метров",
    )
    sub = parser.add_subparsers(dest="command")

    info_parser = sub.add_parser("info", help="параметры видеофайла (шаг 1)")
    info_parser.add_argument("--video", required=True, help="путь к видеофайлу")
    info_parser.add_argument("--no-verify", action="store_true",
                             help="не декодировать файл целиком, верить метаданным")
    info_parser.add_argument("--preview", action="store_true",
                             help="сохранить несколько кадров картинками")
    info_parser.add_argument("--preview-dir", default="out/preview",
                             help="куда сохранять превью (по умолчанию out/preview)")
    info_parser.add_argument("--json", help="сохранить параметры в JSON-файл")
    info_parser.set_defaults(func=cmd_info)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not getattr(args, "command", None):
        parser.print_help()
        return 1

    try:
        return args.func(args)
    except VideoError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
