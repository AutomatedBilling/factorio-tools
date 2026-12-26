"""Compatibility entry point for textures/machined_steel.py."""
if __name__ == "__main__":
    import runpy
    from pathlib import Path
    runpy.run_path(str(Path(__file__).parent / "textures" / "machined_steel.py"), run_name="__main__")
else:
    import sys
    from textures import machined_steel as implementation
    sys.modules[__name__] = implementation
