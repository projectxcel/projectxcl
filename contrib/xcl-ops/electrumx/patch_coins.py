import pathlib
import electrumx.lib.coins as coins

path = pathlib.Path(coins.__file__)
src = path.read_text()
if "class ProjectExcelsior(" not in src:
    path.write_text(src + pathlib.Path("/opt/xcl_coin.py").read_text())
print("patched", path)
