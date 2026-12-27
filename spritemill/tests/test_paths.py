"""Regression checks for the system Python and Blender entry points."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import make
from core.paths import ROOT


class EntryPoints(unittest.TestCase):
    def test_blender_script(self):
        with patch.object(make, "BLENDER", Path(sys.executable)), patch.object(make.subprocess, "run") as run:
            make.run_blender("drum", ROOT / ".preview")
        args = run.call_args.args[0]
        script = Path(args[args.index("--python") + 1])
        self.assertEqual(script, ROOT / "core" / "rig.py")
        self.assertTrue(script.is_file())

    def test_imports_outside_project(self):
        with TemporaryDirectory() as folder:
            env = dict(os.environ, PYTHONPATH=str(ROOT), SPRITEMILL_MOD=folder)
            subprocess.run([sys.executable, "-c",
                            "import sys, make, check; assert 'bpy' not in sys.modules; "
                            "assert str(make.MOD_ROOT) == sys.argv[1]; "
                            "assert str(make.ROOT) == sys.argv[2]", folder, str(ROOT)],
                           cwd=folder, env=env, check=True)
