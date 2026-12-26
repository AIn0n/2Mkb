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

        super().__init__(0, 0, 0, conf.stand_r_mm, conf.stand_r_mm, height)

    def _hole(self):
        hole = cylinder(h=self.h, r=self.hole_r)
        if self.is_teardrop:
            return (hole + cube([self.hole_r, self.hole_r, self.h])).rotateZ(45 + 180)
        return hole

    def _support(self, other: ModelBuilder):
        cube_base = cube([self.r, self.r, self.h]).rotate(45)
        len_ = other.y - self.y
        assert len_ > 0
        support = cube([self.support_dx, len_, self.h]).translateX(-self.support_dx / 2)
        return cube_base + support

    def _stand(self):
        return cylinder(h=self.h, r=self.r)

    def build(self):
        return (self._stand() - self._hole()).translate([self.x, self.y, self.z])

    def build_with_support(self, attach_to: ModelBuilder):
        model = self._stand() + self._support(attach_to) - self._hole()
        return model.translate([self.x, self.y, self.z])

    def get_hole(self):
        return self._hole().translate([self.x, self.y, self.z])


# %%

from tmkb.primitives import CubeBuilder

# %%

stand = StandBuilder(10, conf)
cube_ = CubeBuilder(10, 2, 10)

cube_.move([0, 10, 0])

scad_path = conf.output_dir / "scads"

(cube_.build() + stand.build_with_support(cube_)).save_as_scad("tmp_stand.scad")

part = scad123d.import_scad("tmp_stand.scad")
show(part)
