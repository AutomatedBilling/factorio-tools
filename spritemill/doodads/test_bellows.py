"""Bellows definitions, sockets and still-pose math. No Blender."""

import math
import unittest

from . import Part
from .bellows import (
    CLOSED_PITCH, H_INNER, H_LENGTH, H_MOVE, H_PIN, H_PITCHES, H_PLATE, H_ROD,
    H_STATIONS, H_SUPPORT_Y, H_WRIST, OPEN_PITCH, PANEL, S_BOARD_RIGHT, S_LID,
    S_LUG_AT, S_PIN, S_ROD, S_STATIONS, S_TUYERE, S_WIDE, STUDIES, U_HALF,
    U_INNER, U_LENGTH, U_MOVE, U_PIN, U_PLATE, U_PLATE_SPAN, U_ROD, U_STATIONS,
    U_WRIST, accordion_stations, chamber_length, graded_stations, horizontal_pose,
    panel_lengths, smithy_gap, smithy_pose, upright_pose, wedge_fold_slope,
    wedge_fold_z, wedge_ring, wedge_stations,
)


def _walk(part):
    yield part
    for joint in part.joints:
        yield from _walk(joint.child)


class DefinitionTests(unittest.TestCase):
    def test_three_named_studies(self):
        self.assertEqual(set(STUDIES), {
            "bellows-horizontal", "bellows-smithy", "bellows-upright",
        })
        for part in STUDIES.values():
            self.assertIsInstance(part, Part)
            self.assertIn("foot", part.sockets)
            self.assertEqual(part.sockets["foot"].kind, "base")

    def test_each_study_keeps_moving_parts_separate(self):
        expected = {
            "bellows-horizontal": {
                "Pleated chamber", "Horizontal crank", "Moving plate", "Horizontal rod",
            },
            "bellows-smithy": {
                "Wedge chamber", "Smithy crank", "Hinged lid", "Smithy rod",
            },
            "bellows-upright": {
                "Pleated chamber", "Upright crank", "Upper plate", "Upright rod",
            },
        }
        for name, part in STUDIES.items():
            children = {joint.child.name for joint in part.joints}
            self.assertEqual(children, expected[name])
            self.assertEqual(len(part.joints), 4)

    def test_sockets_used_by_the_still_exist(self):
        needed = {
            "bellows-horizontal": ("axle", "track", "chamber", "throw", "wrist"),
            "bellows-smithy": ("axle", "hinge", "chamber", "throw", "lug"),
            "bellows-upright": ("axle", "track", "chamber", "throw", "wrist"),
        }
        for name, sockets in needed.items():
            part = STUDIES[name]
            for socket in sockets:
                self.assertIn(socket, part.sockets)
            for joint in part.joints:
                self.assertEqual(
                    part.sockets[joint.socket].kind,
                    joint.child.sockets[joint.via].kind,
                )

    def test_constructions_are_not_the_same_assembly(self):
        names = [part.name for part in STUDIES.values()]
        self.assertEqual(len(set(names)), 3)
        builders = [part.build for part in STUDIES.values()]
        self.assertEqual(len(set(builders)), 3)


class FoldMathTests(unittest.TestCase):
    def test_panel_length_is_constant(self):
        for stations in (H_STATIONS, U_STATIONS, accordion_stations(5, 2),
                         accordion_stations(5, 2, closed_at_end=False),
                         graded_stations(H_PITCHES)):
            for length in panel_lengths(stations):
                self.assertAlmostEqual(length, PANEL)

    def test_closed_folds_are_shorter_and_deeper(self):
        stations = accordion_stations(6, 3)
        pitches = [stations[i + 2][0] - stations[i][0] for i in range(0, 12, 2)]
        for pitch in pitches[:3]:
            self.assertAlmostEqual(pitch, OPEN_PITCH)
        for pitch in pitches[3:]:
            self.assertAlmostEqual(pitch, CLOSED_PITCH)
        open_ridge = stations[1][1]
        closed_ridge = stations[7][1]
        self.assertGreater(closed_ridge, open_ridge)
        self.assertGreater(open_ridge, 0.08)

    def test_horizontal_pleats_are_evened(self):
        pitches = [H_STATIONS[i + 2][0] - H_STATIONS[i][0] for i in range(0, 12, 2)]
        self.assertEqual(len(pitches), 6)
        self.assertGreater(pitches[0], pitches[-1])
        self.assertLess(max(pitches) / min(pitches), 1.7)
        self.assertLess(max(pitches) - min(pitches), 0.07)

    def test_chamber_length_matches_the_plate_gap(self):
        self.assertAlmostEqual(chamber_length(H_STATIONS), H_LENGTH)
        self.assertAlmostEqual(H_MOVE - 0.5 * H_PLATE - H_INNER, H_LENGTH)
        self.assertAlmostEqual(U_MOVE - 0.5 * U_PLATE - U_INNER, U_LENGTH)

    def test_rejects_a_fully_open_or_stretched_fold_plan(self):
        with self.assertRaisesRegex(ValueError, "some closed and some open"):
            accordion_stations(6, 0)
        with self.assertRaisesRegex(ValueError, "some closed and some open"):
            accordion_stations(6, 6)
        with self.assertRaisesRegex(ValueError, "stretch"):
            accordion_stations(4, 2, panel=0.08, open_pitch=0.20)
        with self.assertRaisesRegex(ValueError, "stretch"):
            graded_stations((0.12, 0.40))

    def test_wedge_closes_toward_the_hinge(self):
        stations = wedge_stations()
        self.assertEqual(stations, S_STATIONS)
        self.assertGreater(stations[0][1], stations[-1][1])
        self.assertGreater(smithy_gap(S_WIDE), smithy_gap(0.12))
        self.assertAlmostEqual(smithy_pose()["lid"], S_LID)

    def test_wedge_folds_grade_from_flat_board_to_lid(self):
        self.assertAlmostEqual(wedge_fold_slope(0.0), 0.0)
        self.assertGreater(wedge_fold_slope(1.0), wedge_fold_slope(0.5))
        self.assertGreater(wedge_fold_slope(0.5), 0.0)
        hinge_z = wedge_fold_z(0.07, 1.0)
        wide_z = wedge_fold_z(S_WIDE, 1.0)
        self.assertGreater(wide_z, hinge_z)
        self.assertAlmostEqual(wedge_fold_z(S_WIDE, 0.0), wedge_fold_z(0.07, 0.0))
        ring = wedge_ring(0.5, 0.10)
        self.assertGreater(len(ring), 16)
        self.assertEqual(len(ring), len(wedge_ring(0.0, 0.01)))


class PoseMathTests(unittest.TestCase):
    def test_horizontal_rod_meets_the_moving_plate(self):
        pose = horizontal_pose()
        self.assertAlmostEqual(math.dist(pose["pin"], pose["wrist"]), pose["rod"])
        self.assertAlmostEqual(H_ROD, math.hypot(H_PIN[0] - H_WRIST[0], H_PIN[2] - H_WRIST[2]))
        self.assertAlmostEqual(pose["plate"], H_MOVE)
        self.assertEqual(pose["pitches"], H_PITCHES)
        plate = STUDIES["bellows-horizontal"]
        wrist = plate.joints[2].child.sockets["wrist"]
        self.assertAlmostEqual(H_MOVE + wrist.at[0], H_WRIST[0])
        self.assertAlmostEqual(0.06 + wrist.at[2], H_WRIST[2])
        self.assertAlmostEqual(wrist.at[1], H_WRIST[1])

    def test_horizontal_crank_clears_its_support(self):
        pose = horizontal_pose()
        self.assertGreater(pose["support_clearance"], 0.12)
        self.assertGreater(H_SUPPORT_Y, H_WRIST[1])
        self.assertGreater(pose["sweep_low"], -0.20)

    def test_upright_rod_meets_the_upper_plate(self):
        pose = upright_pose()
        self.assertAlmostEqual(math.hypot(U_PIN[0] - U_WRIST[0], U_PIN[2] - U_WRIST[2]), U_ROD)
        self.assertAlmostEqual(pose["chamber"], U_LENGTH)
        wrist = STUDIES["bellows-upright"].joints[2].child.sockets["wrist"]
        self.assertAlmostEqual(U_MOVE + wrist.at[2], U_WRIST[2])
        self.assertAlmostEqual(wrist.at[0], U_WRIST[0])
        self.assertAlmostEqual(wrist.at[1], U_WRIST[1])

    def test_upright_leather_fills_the_plates_and_nozzle_meets_them(self):
        pose = upright_pose()
        self.assertGreater(U_HALF / (0.5 * U_PLATE_SPAN), 0.64)
        self.assertLess(U_HALF + 0.18, 0.5 * U_PLATE_SPAN)
        nozzle = pose["nozzle"]
        self.assertLess(abs(nozzle[0]), 0.5 * U_PLATE_SPAN + 0.12)
        self.assertLess(abs(nozzle[1]), 0.5 * U_PLATE_SPAN + 0.12)

    def test_smithy_rod_meets_the_lid_lug(self):
        pose = smithy_pose()
        self.assertAlmostEqual(
            math.hypot(S_PIN[0] - S_LUG_AT[0], S_PIN[2] - S_LUG_AT[2]), S_ROD)
        self.assertGreater(pose["gap_wide"], pose["gap_hinge"])
        lid = STUDIES["bellows-smithy"].joints[2].child
        lug = lid.sockets["lug"].at
        hinge = STUDIES["bellows-smithy"].sockets["hinge"].at
        self.assertAlmostEqual(hinge[0] + lug[0], S_LUG_AT[0])
        self.assertAlmostEqual(hinge[2] + lug[2], S_LUG_AT[2])
        self.assertGreater(S_LID, 0.2)
        self.assertLess(S_LID, 0.7)

    def test_smithy_tuyere_and_rear_leather_meet_the_boards(self):
        pose = smithy_pose()
        tuyere_root = S_TUYERE[0] - 0.5 * 0.34
        self.assertLess(tuyere_root, S_BOARD_RIGHT)
        self.assertGreater(S_TUYERE[0], S_BOARD_RIGHT - 0.05)
        self.assertAlmostEqual(pose["fold_slope_bottom"], 0.0)
        self.assertGreater(pose["fold_slope_top"], 0.3)
        from .bellows import lid_underside, wedge_fold_z
        self.assertAlmostEqual(wedge_fold_z(S_WIDE, 1.0), lid_underside(S_WIDE))
        back = wedge_ring(0.0, 0.012)
        hinge_x = STUDIES["bellows-smithy"].sockets["hinge"].at[0]
        self.assertTrue(any(abs(point[0] - (hinge_x - 0.035)) < 0.08 for point in back))

    def test_still_pose_is_partly_squeezed(self):
        self.assertGreater(H_LENGTH, 6 * CLOSED_PITCH)
        self.assertLess(H_LENGTH, 6 * OPEN_PITCH)
        self.assertGreater(U_LENGTH, 5 * CLOSED_PITCH)
        self.assertLess(U_LENGTH, 5 * OPEN_PITCH)
        self.assertEqual(upright_pose()["closed"], 2)
        self.assertEqual(upright_pose()["open"], 3)
