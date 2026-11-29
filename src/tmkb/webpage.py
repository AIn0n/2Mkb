from dataclasses import asdict
from functools import reduce
from operator import or_
from pathlib import Path
from shutil import make_archive
from tempfile import TemporaryDirectory

import scad123d
import streamlit as st
from build123d import export_stl
from streamlit_extras.three_viewer import three_viewer

from tmkb.configuration import ConfigSchema, from_dict, load_config
from tmkb.generate import generate_all
from tmkb.helpers import setup_model_to_preview
from tmkb.preview import PreviewOptions, generate_preview_model


def get_zipped_models_path(conf: ConfigSchema, zip_path: str) -> str:
    with TemporaryDirectory() as tmp_models_dir:
        models_path = Path(tmp_models_dir)
        bom = generate_all(conf, out_dir=models_path)
        conf.save_as(models_path / "config.yaml")
        with open(models_path / "bom.txt", "w") as bom_f:
            print(bom, file=bom_f)

        return make_archive(zip_path, "zip", tmp_models_dir)


def get_zipped_models_bytes(conf: ConfigSchema) -> bytes:
    val = None
    with TemporaryDirectory() as tmp_zip_dir:
        archive_fn = get_zipped_models_path(conf, f"{tmp_zip_dir}/tmkb")
        with open(archive_fn, "rb") as f:
            val = f.read()

    assert val is not None
    return val


st.set_page_config(layout="wide")

conf = load_config(path=Path("src/configs/default.conf.yaml"))
conf_dict = asdict(conf)

st.header("2Mkb Keyboard generator")

config_col, preview_col = st.columns([0.3, 0.7])

with config_col:
    with st.container(border=True):
        conf_dict["key_count"] = st.number_input(
            "Key count", min_value=3, max_value=88, value=conf.key_count
        )
        conf_dict["mount_plate_width"] = st.number_input(
            "Mounting plate total thickness (mm)",
            min_value=1.0,
            value=conf.mount_plate_width,
        )
        conf_dict["keycap_height_mm"] = st.number_input(
            "Keycap thickness (mm)",
            min_value=0.1,
            max_value=4.0,
            value=conf.keycap_height_mm,
        )
        conf_dict["white_black_keys_offset_mm"] = st.number_input(
            "Difference between white and black key row (mm)",
            min_value=1.0,
            value=conf.white_black_keys_offset_mm,
        )
        conf_dict["base_height_mm"] = st.number_input(
            "Base height (mm)",
            min_value=1.0,
            value=conf.base_height_mm,
            help="Height from ground to white row keyholes. Change it, if you cannot accomodate the wiring.",
        )

        conf_dict["front_arc_r_mm"] = st.slider(
            "Front arc radius (mm)",
            min_value=0.0,
            max_value=conf_dict["base_height_mm"],
            value=conf.front_arc_r_mm,
        )
        with st.expander("White keys"):
            conf_dict["white_key_dims"]["length"] = st.number_input(
                "Length (u)",
                min_value=1.0,
                value=conf.white_key_dims.length,
                key="white_key_len",
            )
            conf_dict["white_key_dims"]["width"] = st.number_input(
                "Width (u)",
                min_value=1.0,
                value=conf.white_key_dims.width,
                key="white_key_width",
            )
        with st.expander("Black keys"):
            conf_dict["black_key_dims"]["length"] = st.number_input(
                "Length (u)",
                min_value=1.0,
                value=conf.black_key_dims.length,
                key="black_key_len",
            )
            conf_dict["black_key_dims"]["width"] = st.number_input(
                "Width (u)",
                min_value=1.0,
                value=conf.black_key_dims.width,
                key="black_key_width",
            )
        with st.expander("Controller"):
            conf_dict["controller_width_mm"] = st.number_input(
                "Width (mm)", min_value=0.1, value=conf.controller_width_mm
            )
            conf_dict["controller_len_mm"] = st.number_input(
                "Length (mm)", min_value=0.1, value=conf.controller_len_mm
            )
            conf_dict["controller_height_mm"] = st.number_input(
                "Height (mm)", min_value=0.1, value=conf.controller_height_mm
            )

        with st.expander("Screwholes"):
            conf_dict["stand_r_mm"] = st.number_input(
                "Stand radius (mm)",
                min_value=0.1,
                value=conf.stand_r_mm,
                help="Stand is cylinder part at octave model, where screw holes are located.",
            )
            conf_dict["stand_screw_r_mm"] = st.number_input(
                "Screwhole radius (mm)", min_value=0.1, value=conf.stand_screw_r_mm
            )
            conf_dict["teardrop_holes"] = st.checkbox(
                "Teardrop shaped screw hole",
                value=conf.teardrop_holes,
                help="Teardrop shaped holes are recommended for using the screw directly into the printed part. For heat inserts this options can be turned off.",
            )

        with st.expander("Connector"):
            conf_dict["connector_dims"]["base_diff_mm"] = st.number_input(
                "Bases difference (mm)",
                min_value=0.1,
                value=conf.connector_dims.base_diff_mm,
                help="Connectors between modules are made from trapezoids. This parameters set minimum difference between the trapezoid bases.",
            )
            conf_dict["connector_dims"]["margin_mm"] = st.number_input(
                "Margin (mm)",
                min_value=0.1,
                value=conf.connector_dims.margin_mm,
                help="Margin leave free between male and female connector. Change it to make harder/looser fit on connectors.",
            )
            conf_dict["connector_dims"]["cut_off_corners_mm"] = st.number_input(
                "Male connector cut off corner (mm)",
                min_value=0.0,
                value=conf.connector_dims.cut_off_corners_mm,
                help="Define how deeply male connector trapezoids are cut off on the corners. It can make connector fit better, with some under/over extrusion on different printers.",
            )

        with st.expander("Backplates"):
            conf_dict["backplate_dims"]["width_mm"] = st.number_input(
                "Thickness (mm)",
                min_value=0.2,
                value=conf.backplate_dims.width_mm,
                key="backplates_thickness_mm",
            )
            conf_dict["backplate_dims"]["screw_r_mm"] = st.number_input(
                "Screwhole radius (mm)",
                min_value=0.1,
                value=conf.backplate_dims.screw_r_mm,
            )

with preview_col:
    option_col, download_col = st.columns(2)
    option_map = {
        PreviewOptions.KEYS: "Keys",
        PreviewOptions.SEPARATORS: "Separators",
        PreviewOptions.BACKPLATES: "Backplates",
    }
    selection = option_col.pills(
        "Show at preview",
        label_visibility="collapsed",
        options=option_map.keys(),
        format_func=lambda x: option_map[x],
        selection_mode="multi",
        width="stretch",
    )
    preview_options = reduce(or_, selection, PreviewOptions(0))

    final_conf = from_dict(conf_dict)

    with TemporaryDirectory() as tmp_dir:
        tmp_dir_path = Path(tmp_dir)
        p = generate_preview_model(preview_options, final_conf).save_as_scad(
            tmp_dir_path / "full_model.scad"
        )
        part = setup_model_to_preview(scad123d.import_scad(p))
        stl_path = tmp_dir_path / "full_model.stl"
        export_stl(part, stl_path)
        three_viewer(stl_path)

    download_col.download_button(
        "Download zip",
        data=lambda: get_zipped_models_bytes(final_conf),
        file_name="tmkb.zip",
        mime="application/zip",
        type="primary",
        icon=":material/download:",
        width="stretch",
    )
