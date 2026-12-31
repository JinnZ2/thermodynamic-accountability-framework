"""Tests for supply_web/web.py.  python supply_web/test_web.py
Cells named T... are CONSTRUCTED to exercise the rules; they say nothing about the world."""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gaps  # noqa: E402
import web  # noqa: E402


def cell(cid="T1", ins=(10,), outs=(4,), store=6, independent=True, tol=0.03, parts=None):
    flows = [{"id": "i%d" % n, "way": "in", "value": v, "source": "T"} for n, v in enumerate(ins)]
    flows += [{"id": "o%d" % n, "way": "out", "value": v, "source": "T"} for n, v in enumerate(outs)]
    return {"id": cid, "name": cid, "unit": "J", "layer": 0, "flows": flows, "lower_cells": ["below " + cid],
            "store": {"change": store, "independent": independent, "tag": "T", "route": "T", "source": "T", "parts": parts or {}},
            "tolerance": {"fraction": tol}}


def seam(a, b, relation="a==b", ra="r1", rb="r2", between=("T1", "T2")):
    return {"id": "TX", "between": list(between), "unit": "J", "relation": relation, "tolerance_fraction": 0.03,
            "a": {"value": a, "route": ra, "source": "T"}, "b": {"value": b, "route": rb, "source": "T"}}


class CellRules(unittest.TestCase):
    def test_closes(self):
        self.assertEqual(web.close_cell(cell())["state"], web.CLOSES)

    def test_unlisted_flow_shows_as_the_gap(self):
        r = web.close_cell(cell(store=3))          # 3 J left by a way nobody listed
        self.assertEqual((r["state"], r["gap"]), (web.FLAGGED, 3))

    def test_void_gives_no_verdict_and_is_never_zero(self):
        r = web.close_cell(cell(outs=(4, None)))   # would close exactly if the VOID were read as 0
        self.assertEqual((r["state"], r["gap"], r["void"]), (web.OPEN, None, ["o1"]))

    def test_void_part_of_the_store_counts_as_void(self):
        r = web.close_cell(cell(parts={"wood": None}))
        self.assertEqual((r["state"], r["void"]), (web.OPEN, ["store: wood"]))

    def test_void_tolerance_gives_no_verdict(self):
        self.assertEqual(web.close_cell(cell(tol=None))["state"], web.OPEN)

    def test_store_by_subtraction_proves_nothing(self):
        self.assertEqual(web.close_cell(cell(independent=False))["state"], web.EMPTY)

    def test_bad_data_is_refused(self):
        for bad in (float("nan"), float("inf"), "5", True, -1):
            with self.assertRaises(ValueError):
                web.close_cell(cell(ins=(bad,)))

    def test_number_without_a_source_is_refused(self):
        c = cell()
        c["flows"][0]["source"] = None
        with self.assertRaises(ValueError):
            web.close_cell(c)

    def test_store_without_a_source_and_a_line_wider_than_everything_are_refused(self):
        c = cell()
        c["store"]["source"] = None
        for bad in (c, cell(tol=1), cell(tol=-0.1)):
            with self.assertRaises(ValueError):
                web.close_cell(bad)

    def test_two_errors_that_cancel_still_close(self):
        # Known limit, kept visible: closing can't see 2 J of unlisted in balanced by 2 J of unlisted out.
        self.assertEqual(web.close_cell(cell(ins=(8,), outs=(2,)))["state"], web.CLOSES)

    def test_drawdown_counts_toward_turnover(self):
        r = web.close_cell(cell(ins=(1,), outs=(100,), store=-99))
        self.assertEqual((r["state"], r["turnover"]), (web.CLOSES, 100))


class SeamRules(unittest.TestCase):
    def test_states(self):
        self.assertEqual(web.check_seam(seam(100, 101))["state"], web.AGREES)
        self.assertEqual(web.check_seam(seam(100, 120))["state"], web.DISAGREES)
        self.assertEqual(web.check_seam(seam(100, None))["state"], web.ONE_SIDED)
        self.assertEqual(web.check_seam(seam(100, 100, rb="r1"))["state"], web.SAME_ROUTE)

    def test_a_part_may_be_smaller_than_the_whole_not_larger(self):
        self.assertEqual(web.check_seam(seam(10, 100, "a<=b"))["state"], web.AGREES)
        self.assertEqual(web.check_seam(seam(110, 100, "a<=b"))["state"], web.DISAGREES)


class Reattach(unittest.TestCase):
    def small_web(self, t1_store):
        return {"cells": [cell("T1", store=t1_store), cell("T2"), cell("T3"), cell("T4")], "seams": [],
                "waiting_cells": [], "leans_on": {"T2": ["T1"], "T3": ["T2"], "T4": []}}

    def test_failure_is_marked_and_the_rest_stays_in_place(self):
        good, bad = web.run(self.small_web(6)), web.run(self.small_web(3))
        self.assertEqual(good["reattach"], [])
        self.assertEqual(bad["reattach"], [{"cell": "T1", "why": "cell gap", "leaning_on_it": ["T2", "T3"],
                                            "look_down_at": ["below T1"]}])
        self.assertEqual(good["cells"][1:], bad["cells"][1:])

    def test_a_loop_of_leaning_cells_ends(self):
        w = self.small_web(3)
        w["leans_on"]["T1"] = ["T3"]
        self.assertEqual(web.run(w)["reattach"][0]["leaning_on_it"], ["T2", "T3"])

    def test_seam_failure_flags_both_sides(self):
        w = self.small_web(6)
        w["seams"] = [seam(1, 2)]
        self.assertEqual([t["cell"] for t in web.run(w)["reattach"]], ["T1", "T2"])

    def test_unknown_cell_in_a_seam_is_refused(self):
        w = self.small_web(6)
        w["seams"] = [seam(1, 1, between=("T1", "T9"))]
        with self.assertRaises(ValueError):
            web.run(w)


class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = web.load()
        cls.res = web.run(cls.data)
        cls.state = {r["id"]: r for r in cls.res["cells"]}

    def test_states_as_the_page_says(self):
        self.assertEqual({k: v["state"] for k, v in self.state.items()},
                         {"C001": web.CLOSES, "C002": web.OPEN, "C003": web.OPEN, "C004": web.OPEN})
        self.assertEqual([s["state"] for s in self.res["seams"]], [web.DISAGREES, web.ONE_SIDED])

    def test_person_day_matches_the_two_printed_totals(self):
        self.assertEqual(2717 + 53 + 21, 2791)
        self.assertEqual(1817 + 544 + 149 + 142 + 171, 2823)
        self.assertEqual(self.state["C001"]["gap"], 2791 - 2823)

    def test_person_day_would_fail_a_one_percent_line(self):
        c = copy.deepcopy(self.data["cells"][0])
        c["tolerance"]["fraction"] = 0.01
        self.assertEqual(web.close_cell(c)["state"], web.FLAGGED)

    def test_truck_numbers_recompute(self):
        f = {x["id"]: x["value"] for x in self.data["cells"][3]["flows"]}
        self.assertAlmostEqual(f["diesel"], 0.245 * 0.830 * 42.79, places=6)
        self.assertAlmostEqual(f["wheel_work"], 1.02 * 3.6, places=9)
        # second route: drag area 5.031 m2, 5.5 N/kN, 34.4 t, 86.5 km/h; air at 1.2 kg/m3 is ASSUMED
        v = 86.5 / 3.6
        newtons = 0.5 * 1.2 * 5.031 * v * v + 5.5 * 34.4 * 9.81
        self.assertAlmostEqual(newtons / 1000, 3.60, places=2)          # MJ/km
        self.assertLess(abs(newtons / 1000 / f["wheel_work"] - 1), 0.03)

    def test_every_source_named_exists(self):
        for c in self.data["cells"]:
            for item in c["flows"] + [c["store"]]:
                for s in (item["source"] or "").split("+"):
                    self.assertTrue(s == "" or s in self.data["sources"], s)


class Gaps(unittest.TestCase):
    """Every gap carries a symbol, and a frozen number is refused outside where it was measured."""

    def setUp(self):
        self.data, self.gaps = web.load(), gaps.load()
        self.res = web.run(self.data)
        self.by = {g["id"]: g for g in self.gaps}

    def test_every_gap_in_the_web_has_exactly_one_symbol(self):
        gaps.check(self.data, self.res, self.gaps)
        self.assertEqual(len(gaps.needed(self.data, self.res)), 20)

    def test_a_new_void_without_a_symbol_is_refused(self):
        self.data["cells"][0]["flows"][0]["value"] = None
        with self.assertRaisesRegex(ValueError, "gap without a symbol: C001:food"):
            gaps.check(self.data, web.run(self.data), self.gaps)

    def test_a_symbol_on_nothing_or_marked_twice_is_refused(self):
        self.by["G05"]["fills"].append("C009:x")
        with self.assertRaisesRegex(ValueError, "symbol on nothing"):
            gaps.check(self.data, self.res, self.gaps)
        self.by["G05"]["fills"] = ["C003:carbon_in_water", "C003:roots"]
        with self.assertRaisesRegex(ValueError, "marked twice"):
            gaps.check(self.data, self.res, self.gaps)

    def test_frozen_numbers_read_inside_their_scope(self):
        for gid, want in (("G01", 0.28), ("G08", 5.0293465), ("G10", 70.25)):
            g = self.by[gid]
            self.assertAlmostEqual(gaps.read(g, g["frozen"]["scope"], self.res), want, places=6)

    def test_frozen_numbers_fail_loudly_elsewhere(self):
        for gid in ("G01", "G08", "G10"):
            scope = self.by[gid]["frozen"]["scope"]
            for key in scope:
                with self.assertRaises(gaps.ScopeMismatchError):                       # wrong
                    gaps.read(self.by[gid], dict(scope, **{key: "other"}), self.res)
                with self.assertRaises(gaps.ScopeMismatchError):                       # not said
                    gaps.read(self.by[gid], {k: v for k, v in scope.items() if k != key}, self.res)

    def test_forest_gap_in_winter_is_refused_and_every_season_is_void(self):
        g = self.by["G01"]
        with self.assertRaisesRegex(gaps.ScopeMismatchError, "winter"):
            gaps.read(g, dict(g["frozen"]["scope"], season="winter"), self.res)
        self.assertEqual(set(g["split"].values()), {None})

    def test_a_condition_the_record_never_stated_is_refused(self):
        g = self.by["G08"]
        with self.assertRaisesRegex(gaps.ScopeMismatchError, "air_temperature"):
            gaps.read(g, dict(g["frozen"]["scope"], air_temperature=-20), self.res)

    def test_a_gap_with_nothing_frozen_reads_void_not_zero(self):
        self.assertIsNone(gaps.read(self.by["G02"], {}, self.res))

    def test_every_gap_has_an_equation_and_drivers(self):
        for g in self.gaps:
            self.assertTrue(g["equation"] and g["form"] and g["drivers"] and g["drivers_not_known"], g["id"])
            self.assertEqual("frozen" in g, True)

    def test_forest_floor_threshold_is_void_and_its_sources_are_listed(self):
        g = self.by["G18"]
        self.assertIsNone(gaps.read(g, {}, self.res))
        for e in g["evidence"] + g["cutover_cases"]["nearest"]:
            self.assertIn(e["source"], self.data["sources"])
            self.assertTrue(e["tag"])
        self.assertTrue(g["cutover_cases"]["found"].startswith("VOID"))
        self.assertIn("not a documented case", g["cutover_cases"]["owner_observation"]["tag"])

    def test_numbers_repeated_from_the_web_still_match_it(self):
        f = {(c["id"], x["id"]): x["value"] for c in self.data["cells"] for x in c["flows"]}
        d = {(g["id"], x["name"]): x["value_here"] for g in self.gaps for x in g["drivers"]}
        self.assertEqual(d["G06", "F_CO2"], f["C003", "soil_co2"])
        self.assertEqual(d["G08", "m_f' * LHV / v"], f["C004", "diesel"])
        self.assertEqual(d["G08", "P_wheel / v"], f["C004", "wheel_work"])


if __name__ == "__main__":
    unittest.main()
