# %%

from pathlib import Path

import scad123d
from ocp_vscode import show

from tmkb.configuration import load_config
from tmkb.kb_modules import *
from tmkb.preview import PreviewOptions, generate_preview_model

# %%

conf = load_config(Path("../configs/default.conf.yaml"))
conf

# %%

path = conf.output_dir / "full_model"
path.mkdir(exist_ok=True, parents=True)
path = generate_preview_model(
    PreviewOptions.BACKPLATES | PreviewOptions.KEYS, conf
).save_as_scad(path / "full_model.scad")
part = scad123d.import_scad(path)

show(part)


# %%
