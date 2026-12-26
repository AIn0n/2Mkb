from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional, cast

import yaml
from omegaconf import OmegaConf


@dataclass
class KeyDimensions:
    length: float
    width: float

    def length_to_mm(self, conf: ConfigSchema) -> float:
        return self.length * conf.dist_u

    def width_to_mm(self, conf: ConfigSchema) -> float:
        return self.width * conf.dist_u

    def key_offset_y(self, conf: ConfigSchema) -> float:
        return (self.length_to_mm(conf) - conf.mount_u) / 2

    def key_offset_x(self, conf: ConfigSchema) -> float:
        return (self.width_to_mm(conf) - conf.mount_u) / 2


@dataclass
class ConnectorDimensions:
    base_diff_mm: float = 2
    margin_mm: float = 0.06
    cut_off_corners_mm: Optional[float] = None


@dataclass
class BackplateDimensions:
    width_mm: float = 2
    screw_r_mm: float = 2


@dataclass
class ConfigSchema:
    key_count: int

    dist_u: float = 19.5
    white_key_dims: KeyDimensions = field(
        default_factory=lambda: KeyDimensions(length=1.75, width=1.25)
    )
    black_key_dims: KeyDimensions = field(
        default_factory=lambda: KeyDimensions(length=1.75, width=1.0)
    )
    octave_control_key_dims: KeyDimensions = field(
        default_factory=lambda: KeyDimensions(length=1.0, width=1.0)
    )
    backplate_dims: BackplateDimensions = field(default_factory=BackplateDimensions)

    rows_height_diff_mm: float = 12.0

    mount_plate_width: float = 1.25
    mount_u: float = 14

    keycap_u: float = 18
    keycap_height_mm: float = 1.0
    keycap_rounding_corner_mm: float = 2.0

    output_dir: Path = Path("./build/")

    white_black_keys_offset_mm: float = 6.0
    base_height_mm: float = 8.0
    connector_dims: ConnectorDimensions = field(default_factory=ConnectorDimensions)

    stand_r_mm: float = 5.0
    stand_screw_r_mm: float = 0.5
    stand_support: bool = False
    stand_support_width: float = 1.0

    min_key_margin_mm: float = 0.5

    controller_width_mm: float = 50.0
    controller_len_mm: float = 30.0
    controller_height_mm: float = 5.0

    front_arc_r_mm: float = 5
    teardrop_holes: bool = True

    def save_as(self, path: Path) -> None:
        with open(path, "w") as config_file:
            yaml.dump(asdict(self), config_file, default_flow_style=False)


def load_config(path: Path = Path("default.conf.yaml")) -> ConfigSchema:
    yaml_config = OmegaConf.load(path)

    schema = OmegaConf.structured(ConfigSchema)
    merged = OmegaConf.merge(schema, yaml_config)
    return cast(ConfigSchema, OmegaConf.to_object(merged))


def from_dict(d: dict) -> ConfigSchema:
    schema = OmegaConf.structured(ConfigSchema)
    merged = OmegaConf.merge(schema, d)
    return cast(ConfigSchema, OmegaConf.to_object(merged))
