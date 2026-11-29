from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

import scad123d
import streamlit as st
from build123d import export_stl
from streamlit_extras.three_viewer import three_viewer

from tmkb.configuration import from_dict, load_config
from tmkb.preview import PreviewOptions, generate_preview_model, setup_model_to_preview

st.set_page_config(layout="wide")

conf = load_config(path=Path("src/configs/default.conf.yaml"))
conf_dict = asdict(conf)

st.header("2Mkb Keyboard generator")

config_col, preview_col = st.columns([0.3, 0.7])

with config_col:
    conf_dict["key_count"] = st.number_input(
        "Key count", min_value=3, max_value=88, value=conf.key_count
    )

with preview_col:
    with TemporaryDirectory() as tmp_dir:
        tmp_dir_path = Path(tmp_dir)
        p = generate_preview_model(
            PreviewOptions(0), from_dict(conf_dict)
        ).save_as_scad(tmp_dir_path / "full_model.scad")
        part = setup_model_to_preview(scad123d.import_scad(p))
        stl_path = tmp_dir_path / "full_model.stl"
        export_stl(part, stl_path)
        three_viewer(stl_path)
