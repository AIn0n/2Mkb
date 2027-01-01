from solid2 import cube, cylinder

from tmkb.configuration import ConfigSchema

from .base_builders import ModelBuilder


class StandBuilder(ModelBuilder):
    SQRT_OF_2 = 1.4142135623730951

    def __init__(self, height: float, conf: ConfigSchema):
        self.r = conf.stand_r_mm
        self.h = height
        self.hole_r = conf.stand_screw_r_mm
        self.is_teardrop = conf.teardrop_holes
        if self.is_teardrop:
            assert self.r > (self.hole_r * self.SQRT_OF_2), (
                "hole radius is too small, increase the total stand radius or turn off teardrop shape feature"
            )
        super().__init__(0, 0, 0, conf.stand_r_mm, conf.stand_r_mm, height)

    def _hole(self):
        hole = cylinder(h=self.h, r=self.hole_r)
        if self.is_teardrop:
            return (hole + cube([self.hole_r, self.hole_r, self.h])).rotateZ(45 + 180)
        return hole

    def _stand(self):
        return cylinder(h=self.h, r=self.r) - self._hole()

    def build(self):
        return self._stand().translate([self.x, self.y, self.z])

    def get_hole(self):
        return self._hole().translate([self.x, self.y, self.z])
