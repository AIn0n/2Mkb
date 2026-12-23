from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from enum import Enum, auto
from functools import cached_property
from pathlib import Path
from typing import Any, Sequence

import scad123d
from build123d import export_step, export_stl


class XPos(Enum):
    LEFT = auto()
    CENTER = auto()
    RIGHT = auto()


class YPos(Enum):
    FRONT = auto()
    CENTER = auto()
    BACK = auto()


class ZPos(Enum):
    TOP = auto()
    CENTER = auto()
    BOTTOM = auto()


@dataclass
class RelativeCoords:
    xpos: XPos | None = None
    ypos: YPos | None = None
    zpos: ZPos | None = None


class ModelBuilder(ABC):
    @property
    def end_x(self) -> float:
        return self.x + self.dx

    @property
    def end_y(self) -> float:
        return self.y + self.dy

    @property
    def end_z(self) -> float:
        return self.z + self.dz

    def __init__(self, x: float, y: float, z: float, dx: float, dy: float, dz: float):
        self.x: float = x
        self.y: float = y
        self.z: float = z
        self.dx: float = dx
        self.dy: float = dy
        self.dz: float = dz

    def move(self, pos: Sequence[float]) -> None:
        assert len(pos) == 3
        self.x += pos[0]
        self.y += pos[1]
        self.z += pos[2]

    def move_rel(
        self,
        other: ModelBuilder,
        anchor: RelativeCoords,
        alignment: RelativeCoords | None = None,
    ) -> None:
        assert any(asdict(anchor).values()), (
            "At least one value to anchor have to be set up"
        )

        if anchor.xpos is not None:
            if anchor.xpos == XPos.LEFT:
                self.x = other.x - self.dx
            else:
                self.x = other.x + other.dx

        if anchor.ypos is not None:
            if anchor.ypos == YPos.FRONT:
                self.y = other.y - self.dy
            else:
                self.y = other.y + other.dy

        if anchor.zpos is not None:
            if anchor.zpos == ZPos.BOTTOM:
                self.z = other.z - self.dz
            else:
                self.z = other.z + other.dz

        if alignment is None:
            return None

        if alignment.xpos is not None:
            self.x = other.x
            if alignment.xpos == XPos.CENTER:
                self.x += (other.dx - self.dx) / 2
            elif alignment.xpos == XPos.RIGHT:
                self.x += other.dx - self.dx

        if alignment.ypos is not None:
            self.y = other.y
            if alignment.ypos == YPos.CENTER:
                self.y += (other.dy - self.dy) / 2
            elif alignment.ypos == YPos.BACK:
                self.y += other.dy - self.dy

        if alignment.zpos is not None:
            self.z = other.z
            if alignment.zpos == ZPos.CENTER:
                self.z += (other.dz - self.dz) / 2
            elif alignment.zpos == ZPos.TOP:
                self.z += other.dz - self.dz

    @abstractmethod
    def build(self) -> Any: ...

    def to_stl(self, path: Path) -> None:
        self.build().save_as_stl(path)

    def as_scad(self, path: Path) -> Path:
        """returns saved file path"""
        self.build().save_as_scad(path)
        return path

    def full_export(self, dir: Path, fn: str) -> tuple[Path, Path, Path]:
        scad_path = self.as_scad(dir / "scads" / f"{fn}.scad")
        stl_path = dir / "stls" / f"{fn}.stl"
        step_path = dir / "steps" / f"{fn}.step"

        part = scad123d.import_scad(scad_path)

        export_stl(part, stl_path)
        export_step(part, step_path)

        return (scad_path, stl_path, step_path)


class GroupBuilder(ModelBuilder):
    @cached_property
    def movable_parts(self) -> Sequence[ModelBuilder]:
        res = []
        for attr in vars(self).values():
            if isinstance(attr, ModelBuilder):
                res.append(attr)
            if isinstance(attr, Sequence) and all(
                map(lambda x: isinstance(x, ModelBuilder), attr)
            ):
                res.extend(attr)
        return res

    def __init__(self):
        super().__init__(0, 0, 0, 0, 0, 0)
        self.update_size_and_loc()

    def build_all(self) -> Any:
        first, *rest = self.movable_parts
        model = first.build()
        for part in rest:
            model += part.build()
        return model

    def update_size_and_loc(self) -> None:
        first_part = self.movable_parts[0]
        self.x, self.y, self.z = first_part.x, first_part.y, first_part.z
        max_x, max_y, max_z = first_part.end_x, first_part.end_y, first_part.end_z
        for el in self.movable_parts[1:]:
            self.x = min(self.x, el.x)
            self.y = min(self.y, el.y)
            self.z = min(self.z, el.z)

            max_x = max(max_x, el.end_x)
            max_y = max(max_y, el.end_y)
            max_z = max(max_z, el.end_z)

        self.dx = max_x - self.x
        self.dy = max_y - self.y
        self.dz = max_z - self.z

    def move_rel(
        self,
        other: ModelBuilder,
        anchor: RelativeCoords,
        alignment: RelativeCoords | None = None,
    ) -> None:
        old_x, old_y, old_z = self.x, self.y, self.z
        super().move_rel(other, anchor, alignment)
        offset_x = self.x - old_x
        offset_y = self.y - old_y
        offset_z = self.z - old_z

        self.move([offset_x, offset_y, offset_z])
        self.update_size_and_loc()

    def move(self, pos: Sequence[float]) -> None:
        for part in self.movable_parts:
            part.move(pos)

        return super().move(pos)
