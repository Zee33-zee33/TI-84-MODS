import struct
import sys
import unittest

from basic_harness import GAMES, Machine

sys.path.insert(0, str(GAMES / "tools"))
from build_ce import tokenize


class TriFuseTests(unittest.TestCase):
    def fixture(self, board, key, rolls=(), *, result="waiting"):
        game = Machine("TRIFUSE", keys=[key], rolls=[1, 1, 1, 1, 1, 1, *rolls])
        game.run(until=lambda m: m.lines[m.pc] == "0→F")
        game.vars["[A]"] = board
        if result == "end":
            game.keys.clear()
            game.keys.append(45)
            game.run()
        else:
            game.run(until=lambda m: not m.keys and m.lines[m.pc] == "getKey→K")
        return game

    def test_opening_spawns_three_cells(self):
        game = Machine("TRIFUSE", keys=[45])
        game.run()
        self.assertTrue(game.stopped)
        self.assertEqual(sum(value != 0 for row in game.vars["[A]"] for value in row), 3)

    def test_merges_three_toward_each_edge_and_never_remerges(self):
        cases = [
            (24, [[1, 1, 1, 1], [0]*4, [0]*4, [0]*4], (0, 0), (0, 1)),
            (26, [[1, 1, 1, 1], [0]*4, [0]*4, [0]*4], (0, 3), (0, 2)),
            (25, [[1, 0, 0, 0] for _ in range(4)], (0, 0), (1, 0)),
            (34, [[1, 0, 0, 0] for _ in range(4)], (3, 0), (2, 0)),
        ]
        for key, board, target, leftover in cases:
            with self.subTest(key=key):
                game = self.fixture(board, key)
                values = game.vars["[A]"]
                self.assertEqual(values[target[0]][target[1]], 3)
                self.assertEqual(values[leftover[0]][leftover[1]], 1)
                self.assertEqual(sum(value != 0 for row in values for value in row), 3)
                self.assertEqual(game.vars["S"], 3)

    def test_noop_never_spawns(self):
        board = [[1, 0, 0, 0], [0]*4, [0]*4, [0]*4]
        game = self.fixture(board, 24)
        self.assertEqual(game.vars["[A]"], board)

    def test_full_unmergeable_board_ends(self):
        board = [[1, 3, 1, 3], [3, 1, 3, 1]] * 2
        game = self.fixture(board, 45, result="end")
        self.assertIn("BOARD JAMMED", game.writes)
        self.assertTrue(game.stopped)

    def test_win_takes_priority_over_a_full_board(self):
        board = [[243, 3, 1, 3], [3, 1, 3, 1], [1, 3, 1, 3], [3, 1, 3, 1]]
        game = self.fixture(board, 45, result="end")
        self.assertIn("243 REACHED", game.writes)


class DropStackTests(unittest.TestCase):
    def wait_for_input(self, game):
        game.run(until=lambda m: m.pc == m.labels["WT"])

    def test_all_six_shapes_spawn_inside_board(self):
        for piece in range(1, 7):
            with self.subTest(piece=piece):
                game = Machine("DROPSTK", rolls=[piece])
                self.wait_for_input(game)
                self.assertEqual(game.vars["P"], piece)
                count = game.vars["L₄"][piece-1]
                positions = game.vars["L₃"][:2*count]
                cells = list(zip(positions[::2], positions[1::2]))
                self.assertEqual(len(set(cells)), count)
                self.assertTrue(all(1 <= x <= 8 and 1 <= y <= 8 for x, y in cells))

    def test_left_boundary_and_blocked_rotation_preserve_last_placement(self):
        game = Machine("DROPSTK", rolls=[1])
        self.wait_for_input(game)
        game.keys.extend([24, 24, 24, 45])
        game.run()
        self.assertEqual(game.vars["X"], 2)
        self.assertTrue(game.stopped)

        game = Machine("DROPSTK", rolls=[1])
        self.wait_for_input(game)
        game.vars["[A]"][0][2] = 1
        game.keys.extend([25, 45])
        game.run()
        self.assertEqual(game.vars["D"], 0)

    def test_falling_on_elapsed_clock_without_key(self):
        game = Machine("DROPSTK", rolls=[1])
        self.wait_for_input(game)
        game.clock = 3
        game.step()
        self.wait_for_input(game)
        self.assertEqual(game.vars["Y"], 3)
        self.assertEqual(game.vars["T"], 3)

    def test_hard_drop_clears_two_consecutive_full_rows(self):
        game = Machine("DROPSTK", rolls=[5, 1])
        self.wait_for_input(game)
        for row in game.vars["[A]"][-2:]:
            row[:] = [1, 1, 0, 0, 1, 1, 1, 1]
        game.keys.extend([105, 45])
        game.run()
        self.assertEqual(game.vars["L"], 2)
        self.assertEqual(game.vars["S"], 164)
        self.assertEqual(sum(map(sum, game.vars["[A]"])), 0)

    def test_overflow_then_restart(self):
        game = Machine("DROPSTK", rolls=[1, 2, 3])
        self.wait_for_input(game)
        game.vars["[A]"][0][2] = 1
        game.keys.extend([105, 105, 45])
        game.run()
        self.assertIn("STACK OVERFLOW", game.writes)
        self.assertEqual(game.vars["P"], 3)
        self.assertEqual(game.vars["S"], 0)


class PixelRacerTests(unittest.TestCase):
    def play_tick(self, game, key=0):
        if key:
            game.keys.append(key)
        game.clock += game.vars["U"]
        game.step()
        game.run(until=lambda m: m.pc in (m.labels["IN"], m.labels["GO"]))

    def test_tracks_distance_pacing_and_top_speed_traffic(self):
        game = Machine("PIXELRUN")
        game.run(until=lambda m: m.pc == m.labels["IN"])
        self.assertEqual(game.vars["P"], 2)
        for _ in range(20):
            self.play_tick(game)
        self.assertEqual(game.vars["S"], 20)
        self.assertEqual(game.vars["U"], 1)
        self.assertEqual(game.vars["F"], 3)
        self.assertIn("XXX", game.writes)

    def test_lane_clamps_collision_and_new_run(self):
        game = Machine("PIXELRUN", keys=[24,24])
        game.run(until=lambda m: not m.keys and m.pc == m.labels["IN"])
        self.assertEqual(game.vars["P"], 1)
        for _ in range(7):
            self.play_tick(game)
        self.assertEqual(game.pc,game.labels["GO"])
        game.keys.append(105)
        game.run(until=lambda m: not m.keys and m.pc == m.labels["IN"])
        self.assertEqual(game.vars["S"], 0)
        self.assertEqual(game.vars["B"], 6)
        self.assertEqual(game.vars["P"], 2)
        game.keys.append(45)
        game.run()
        self.assertTrue(game.stopped)


class TransferTests(unittest.TestCase):
    def test_binary_entries_match_source_and_have_valid_metadata(self):
        for name, version in (("DROPSTK", 0x26), ("TRIFUSE", 0x03), ("SMARTPLY", 0x03), ("PIXELRUN", 0x23), ("KARENM", 0x23), ("CALCLAB", 0x03)):
            with self.subTest(program=name):
                packet = (GAMES / "ce" / f"{name}.8xp").read_bytes()
                self.assertEqual(packet[:11], b"**TI83F*\x1a\x0a\x13")
                region_size, = struct.unpack_from("<H", packet, 53)
                region = packet[55:-2]
                self.assertEqual(len(region), region_size)
                checksum, = struct.unpack("<H", packet[-2:])
                self.assertEqual(sum(region) & 0xFFFF, checksum)
                size, length, kind, raw_name, flags, archived, repeated = struct.unpack_from("<HHB8sBBH", region)
                self.assertEqual((size, kind, flags, archived), (13, 5, version, 0))
                self.assertEqual(raw_name.rstrip(b"\x00").decode(), name)
                self.assertEqual(length, repeated)
                self.assertEqual(length, len(region) - 17)
                payload_length, = struct.unpack_from("<H", region, 17)
                self.assertEqual(payload_length, len(region) - 19)
                source = (GAMES / "ti-basic" / f"{name}.txt").read_text(encoding="utf-8")
                self.assertEqual(tokenize(name, source), region[19:])


if __name__ == "__main__":
    unittest.main()
