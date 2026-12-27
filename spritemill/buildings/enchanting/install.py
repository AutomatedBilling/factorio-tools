"""Install the three static clay renders without overwriting the review images."""
from shutil import copyfile
from core.paths import MOD_ROOT, PREVIEW, PREVIEW_MOD
from core.sprites import build_bundle
from core.subjects import Subject, MINER


def install():
    folder = PREVIEW/"altar"
    for key in ("mint", "dial", "bridge"):
        stem = "altar-" + key
        for suffix in ("-raw.png", "-shadow-raw.png"):
            copyfile(folder/(key+suffix), folder/(stem+suffix))
        build_bundle(folder, Subject(stem, MINER))
        entity = MOD_ROOT/"graphics/entity"/stem
        entity.mkdir(parents=True, exist_ok=True)
        for suffix in (".png", "-shadow.png"):
            copyfile(folder/(stem+suffix), entity/(stem+suffix))
        copyfile(folder/(stem+"-icon.png"), MOD_ROOT/"graphics/icons"/(stem+".png"))
        copyfile(folder/(stem+".lua"), MOD_ROOT/(stem+".lua"))
    copyfile(PREVIEW_MOD/"altar-preview.lua", MOD_ROOT/"altar-preview.lua")
    for filename, method in (("data.lua","register"),("control.lua","commands")):
        path = MOD_ROOT/filename
        line = f'require("altar-preview").{method}()'
        if line not in path.read_text(encoding="utf8"):
            with path.open("a", encoding="utf8") as f:
                f.write("\n"+line+"\n")


if __name__ == "__main__":
    install()
