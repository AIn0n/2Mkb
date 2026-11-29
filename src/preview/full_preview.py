# %%

from enum import Flag
from pathlib import Path
from typing import Union

import scad123d
from ocp_vscode import show

from tmkb.configuration import ConfigSchema, load_config
from tmkb.generate import _get_partial_keys_cnt
from tmkb.kb_modules import *
from tmkb.kb_modules.protocols import HasKeys
from tmkb.primitives.base_builders import GroupBuilder, RelativeCoords, XPos, YPos, ZPos

# %%

conf = load_config(Path("../configs/default.conf.yaml"))
conf

# %%

PreviewElement = Union[OctaveBuilder, CrontrollerCaseBuilder]


def key_to_preview(builder: MxKeyBuilder):
    builder.move([conf.mount_u / 2, conf.mount_u / 2, conf.mount_u / 2])
    return builder.build(rotation=180)


def build_with_keys(builder: HasKeys, conf: ConfigSchema):
    model = builder.build(printing_orientation=False)
    for type_ in MxKeyType:
        for x, y, z in builder.get_total_key_positions(type_):
            key: MxKeyBuilder = MxKeyBuilder.mx_key_factory(type_, conf)
            key.move([x, y, z])
            model += key_to_preview(key)
    return model


# %%


class PreviewOptions(Flag):
    KEYS = 1
    BACKPLATES = 2
    SEPARATORS = 4


# %%


def get_positioned_backplate_model(
    builder: GroupBuilder, seperate: bool, conf: ConfigSchema
):
    backplate = BackplateBuilder(builder, conf)
    backplate.move_rel(
        builder,
        anchor=RelativeCoords(zpos=ZPos.BOTTOM),
        alignment=RelativeCoords(xpos=XPos.CENTER, ypos=YPos.CENTER),
    )
    if seperate:
        backplate.move([0, 0, -10])
    return backplate.build()


def generate_preview_model(options: PreviewOptions, conf: ConfigSchema):
    has_separators = PreviewOptions.SEPARATORS in options

    partial_octave_num_of_keys = _get_partial_keys_cnt(conf.key_count)
    keys_per_octave = [7] * (conf.key_count // 12) + [partial_octave_num_of_keys[0]]

    octaves = [OctaveBuilder(n, conf) for n in keys_per_octave]

    case_ = CrontrollerCaseBuilder(octaves[0], conf)
    cap = EndCapBuilder(octaves[0], conf)

    model = cap.build(printing_orientation=False)
    if PreviewOptions.BACKPLATES in options:
        model += get_positioned_backplate_model(cap, has_separators, conf)

    elements: tuple[PreviewElement, ...] = (case_, *octaves)
    prev: GroupBuilder = cap
    for el in reversed(elements):
        el.move_rel(
            prev,
            anchor=RelativeCoords(xpos=XPos.LEFT),
            alignment=RelativeCoords(ypos=YPos.CENTER),
        )
        if PreviewOptions.SEPARATORS in options:
            el.move([-10, 0, 0])

        if PreviewOptions.KEYS in options:
            model += build_with_keys(el, conf)
        else:
            model += el.build(printing_orientation=False)

        if PreviewOptions.BACKPLATES in options:
            model += get_positioned_backplate_model(el, has_separators, conf)

        prev = el
    return model


# %%

path = conf.output_dir / "full_model"
path.mkdir(exist_ok=True, parents=True)
path = generate_preview_model(
    PreviewOptions.BACKPLATES | PreviewOptions.KEYS, conf
).save_as_scad(path / "full_model.scad")
part = scad123d.import_scad(path)

show(part)


# %%
