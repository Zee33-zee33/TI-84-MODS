import math
import unittest

from basic_harness import Machine


class CalculusTests(unittest.TestCase):
    def run_lab(self, menu, inputs, graph=lambda x: x*x):
        lab = Machine("CALCLAB", choices=[menu,"EX"], inputs=inputs, graph=graph)
        lab.run()
        self.assertTrue(lab.stopped)
        return lab

    def test_target_equation_with_reversed_bounds(self):
        lab = self.run_lab("RT", [2, 2, 0])
        self.assertAlmostEqual(lab.vars["M"], math.sqrt(2), places=9)
        self.assertAlmostEqual(lab.vars["H"], 0, places=9)

    def test_exact_endpoint(self):
        lab = self.run_lab("RT", [4,2,3])
        self.assertEqual(lab.vars["M"],2)
        self.assertEqual(lab.vars["H"],0)

    def test_unbracketed_equation_warns(self):
        lab = self.run_lab("RT", [0,-1,1], graph=lambda x:x*x+4)
        self.assertIn("NO BRACKET FOUND", lab.writes)

    def test_discontinuity_is_flagged_by_large_residual(self):
        lab = self.run_lab("RT", [0,-1,2], graph=lambda x:1/x)
        self.assertIn("CHECK DISCONTINUITY", lab.writes)
        self.assertGreater(abs(lab.vars["H"]),1)

    def test_slope_and_tangent(self):
        slope = self.run_lab("DV", [3], graph=lambda x:x**3)
        self.assertAlmostEqual(slope.vars["M"],27,places=6)
        tangent = self.run_lab("TN", [3])
        self.assertAlmostEqual(tangent.vars["M"],6,places=6)
        self.assertAlmostEqual(tangent.vars["C"],-9,places=6)

    def test_signed_integrals_and_zero_interval(self):
        forward = self.run_lab("IG",[0,2])
        reverse = self.run_lab("IG",[2,0])
        same = self.run_lab("IG",[2,2])
        self.assertAlmostEqual(forward.vars["M"],8/3)
        self.assertAlmostEqual(reverse.vars["M"],-8/3)
        self.assertEqual(same.vars["M"],0)
        self.assertIn("AVERAGE UNDEFINED",same.writes)
        self.assertAlmostEqual(forward.writes[-3],4/3)
        self.assertAlmostEqual(forward.writes[-1],2)
        self.assertAlmostEqual(reverse.writes[-3],4/3)
        self.assertAlmostEqual(reverse.writes[-1],2)

    def test_stationary_point_bracket(self):
        lab = self.run_lab("SP",[0,4],graph=lambda x:(x-2)**2+3)
        self.assertAlmostEqual(lab.vars["M"],2,places=8)
        self.assertEqual(lab.writes[-1],3)


class KarenTests(unittest.TestCase):
    def test_all_conversions(self):
        samples=[
            ("MK",100,160.9344),("KM",160.9344,100),("FM",10,3.048),
            ("MF",3.048,10),("FC",212,100),("CF",100,212),
        ]
        for menu,value,want in samples:
            with self.subTest(menu=menu):
                game=Machine("KARENM",choices=["UN",menu,"MN","EX"],inputs=[value])
                game.run()
                self.assertAlmostEqual(game.vars["R"],want)
                self.assertTrue(game.stopped)

    def test_timer_pauses_and_resumes_then_completes(self):
        game=Machine("KARENM",choices=["FT","EX"],inputs=[1])
        at_clock=lambda m:m.pc==m.labels["CK"]
        game.run(at_clock)
        game.clock=18
        game.keys.append(105)
        game.step()
        game.run(at_clock)
        self.assertEqual((game.vars["D"],game.vars["U"]),(42,1))
        game.clock=66
        game.keys.append(105)
        game.step()
        game.run(at_clock)
        self.assertEqual((game.vars["R"],game.vars["U"]),(42,0))
        game.clock=108
        game.step()
        game.run()
        self.assertIn("FOCUS BLOCK COMPLETE",game.writes)
        self.assertTrue(game.stopped)

    def test_timer_rejects_nonwhole_minutes(self):
        game=Machine("KARENM",choices=["FT","EX"],inputs=[1.5])
        game.run()
        self.assertIn("ENTER 1 TO 120 MIN",game.writes)

    def test_launcher_routes_to_each_new_tool(self):
        game=Machine("SMARTPLY",choices=["KA","CL","EX"])
        game.run()
        self.assertEqual(game.calls,["KARENM","CALCLAB"])


if __name__ == "__main__":
    unittest.main()
