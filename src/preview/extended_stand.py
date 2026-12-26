# %%

from pathlib import Path

import scad123d
from ocp_vscode import show
from solid2 import cube, cylinder

from tmkb.configuration import ConfigSchema, load_config
from tmkb.primitives import ModelBuilder

# %%

conf = load_config(Path("../configs/default.conf.yaml"))
conf

# %%


class StandBuilder(ModelBuilder):
    def __init__(
        self,
        height: float,
        conf: ConfigSchema,
    ):
        self.h = height

        self.r = conf.stand_r_mm
        self.hole_r = conf.stand_screw_r_mm
        self.support_dx = conf.stand_support_width
        self.is_supported = conf.stand_support
        self.is_teardrop = conf.teardrop_holes
        self.attached_to: ModelBuilder | None = None

        super().__init__(0, 0, 0, conf.stand_r_mm, conf.stand_r_mm, height)

    def _hole(self):
        hole = cylinder(h=self.h, r=self.hole_r)
        if self.is_teardrop:
            return (hole + cube([self.hole_r, self.hole_r, self.h])).rotateZ(45 + 180)
        return hole

    def attach_to(self, other: ModelBuilder) -> None:
        self.attached_to = other

    def _support(self):
        assert self.attached_to is not None
        cube_base = cube([self.r, self.r, self.h]).rotate(45)
        len_ = self.attached_to.y - self.y
        assert len_ > 0
        support = cube([self.support_dx, len_, self.h]).translateX(-self.support_dx / 2)
        return cube_base + support

    def _stand(self):
        return cylinder(h=self.h, r=self.r)

    def build(self):
        model = (
            self._stand() - self._hole()
            if self.attached_to is None or self.is_supported is False
            else self._stand() + self._support() - self._hole()
        )
        return model.translate([self.x, self.y, self.z])

    def get_hole(self):
        return self._hole().translate([self.x, self.y, self.z])


# %%

from tmkb.primitives import CubeBuilder

# %%

stand = StandBuilder(10, conf)
cube_ = CubeBuilder(10, 2, 10)

stand.attach_to(cube_)

cube_.move([0, 10, 0])

scad_path = conf.output_dir / "scads"

(cube_.build() + stand.build()).save_as_scad("tmp_stand.scad")

part = scad123d.import_scad("tmp_stand.scad")
show(part)
