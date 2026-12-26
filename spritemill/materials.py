"""Compatibility entry point for textures/materials.py."""
if __name__ == "__main__":
    import runpy
    from pathlib import Path
    runpy.run_path(str(Path(__file__).parent / "textures" / "materials.py"), run_name="__main__")
else:
    import sys
    from textures import materials as implementation
    sys.modules[__name__] = implementation
