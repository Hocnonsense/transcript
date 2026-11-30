"""Bitmap and vector image output for report renderers."""

from abc import abstractmethod
from pathlib import Path
from typing import overload

from ..tmd import write
from .bitmap import Bitmap
from .svg import svg


class ImageDumpMixin:
    """Write a rendered image to disk or wrap it as a bitmap or SVG snapshot."""

    @abstractmethod
    def _dump(self, format: str | None = None) -> str | bytes:
        """Encode the image in the requested, normalized format.
        str -> svg, bytes -> bitmap.
        """
        ...

    @overload
    def dump(self, path: None = None, format: str | None = None) -> svg | Bitmap: ...

    @overload
    def dump(self, path: str | Path, format: str | None = None) -> None: ...

    def dump(self, path: str | Path | None = None, format: str | None = None):
        """Use an explicit format, a filename suffix, or SVG for a snapshot."""
        if format is None:
            format = Path(path).suffix if path else None
        if format:
            format = format.lstrip(".").lower()
        data = self._dump(format)
        if path is None:
            if isinstance(data, bytes):
                return Bitmap(data)
            return svg(data)
        write(Path(path), data)
