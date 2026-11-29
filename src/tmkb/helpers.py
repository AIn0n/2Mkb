from functools import cache

import build123d as bt

from tmkb.constants import WHITE_TO_BLACK_KEY_RATIO


@cache
def get_partial_keys_cnt(key_count: int) -> tuple[int, int]:
    free_keys = key_count % 12
    partial_octave_keys = max(
        filter(lambda x: sum(x) <= free_keys, WHITE_TO_BLACK_KEY_RATIO.items()), key=sum
    )
    # returns white keys, black keys combo
    return partial_octave_keys


def setup_model_to_preview(part):
    bb = part.bounding_box()
    center = bb.center()
    moved = part.moved(bt.Location((-center.X, -center.Y, -center.Z)))
    return bt.Rot(bt.Axis.X, -90) * moved
