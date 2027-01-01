# -*- coding: utf-8 -*-
"""Analytical verification unit tests across all 10 cathodic protection engineering domains."""

import math
import unittest
import judun_cp as cp


class TestJudunCp10PhysicsDomains(unittest.TestCase):
    def test_01_wenner_soil_resistivity(self):
        rho_m = cp.wenner_soil_resistivity_ohm_m(spacing_m=3.0, resistance_ohm=1.5)
        rho_cm = cp.wenner_soil_resistivity(spacing_m=3.0, resistance_ohm=1.5)
        self.assertAlmostEqual(rho_m, 2.0 * math.pi * 3.0 * 1.5, places=6)
        self.assertAlmostEqual(rho_cm, rho_m * 100.0, places=4)

    def test_02_dwight_vertical_and_horizontal(self):
        r_v = cp.dwight_vertical_resistance(rho_ohm_m=25.0, length_m=2.0, diameter_m=0.219)
        expected_v = (25.0 / (4.0 * math.pi)) * (math.log(16.0 / 0.219) - 1.0)
        self.assertAlmostEqual(r_v, expected_v, places=6)
        r_deep = cp.dwight_vertical_resistance(rho_ohm_m=25.0, length_m=20.0, diameter_m=0.25, deep_well=True)
        self.assertGreater(r_deep, 0.3)
        self.assertLess(r_deep, r_v)
        r_h = cp.dwight_horizontal_resistance(rho_ohm_m=20.0, length_m=50.0, diameter_m=0.02, depth_m=1.2)
        self.assertGreater(r_h, 0.1)

    def test_03_sunde_parallel_and_auto_multistation_tru(self):
        bed = cp.sunde_parallel_groundbed(rho_ohm_m=30.0, n_anodes=10, length_m=2.0, diameter_m=0.219, spacing_m=5.0)
        self.assertGreater(bed["crowding_factor"], 1.05)
        # High-voltage stress case (>95V single loop) must auto-split into >=2 distributed TRU stations
        tru_split = cp.size_iccp_rectifier_station(current_a=60.0, r_groundbed_ohm=3.2, r_cable_ohm=0.3)
        self.assertGreaterEqual(tru_split["n_stations"], 2)
        self.assertLessEqual(tru_split["design_voltage_per_station_v"], 95.0)

    def test_04_iso15589_coating_and_pipeline_demand(self):
        fc = cp.coating_breakdown_factor(years=25, f_initial=0.005, delta_f_per_yr=0.0006)
        self.assertAlmostEqual(fc, 0.020, places=6)
        amps = cp.pipeline_current_demand(od_mm=508.0, length_km=50.0, breakdown_factor=fc, bare_j_a_m2=0.020)
        self.assertAlmostEqual(amps, math.pi * 0.508 * 50000.0 * 0.020 * 0.020, places=5)

    def test_05_faraday_mass_and_life_inversion(self):
        mass = cp.faraday_anode_mass(current_a=2.5, years=25.0, consumption_kg_a_yr=4.38, utilization=0.85)
        life = cp.anode_service_life_years(net_mass_kg=mass, current_a=2.5, consumption_kg_a_yr=4.38, utilization=0.85)
        self.assertAlmostEqual(life, 25.0, places=6)

    def test_06_iec60228_cable_loop_drop(self):
        v = cp.cable_loop_voltage_drop(csa_mm2=16.0, one_way_m=150.0, current_a=20.0, temp_c=20.0)
        self.assertAlmostEqual(v, 20.0 * (300.0 * 0.017241 / 16.0), places=6)

    def test_07_iso18086_ac_corrosion_density(self):
        low = cp.induced_ac_current_density(v_ac_rms=4.0, rho_ohm_m=50.0)
        self.assertFalse(low["mitigation_required"])
        high = cp.induced_ac_current_density(v_ac_rms=18.0, rho_ohm_m=15.0)
        self.assertTrue(high["touch_limit_15v_exceeded"])
        self.assertTrue(high["mitigation_required"])

    def test_08_api651_tank_bottom_grid(self):
        grid = cp.api651_tank_bottom_mmo_grid(tank_diameter_m=40.0, current_density_ma_m2=15.0, ribbon_spacing_m=1.5, cond_bar_spacing_m=6.0)
        self.assertAlmostEqual(grid["tank_area_m2"], round(math.pi * 400.0, 2), places=2)
        self.assertGreater(grid["mmo_ribbon_length_m"], 800.0)

    def test_09_iso12696_concrete_mesh(self):
        zone = cp.iso12696_concrete_mesh(concrete_m2=200.0, steel_ratio=0.85, j_steel_ma_m2=15.0)
        self.assertAlmostEqual(zone["zone_amps"], 2.55, places=3)
        self.assertAlmostEqual(zone["min_anode_m2"], round(2.55 / 0.110, 2), places=2)

    def test_10_reference_electrode_and_shunt(self):
        # -800 mV vs seawater Ag/AgCl (+250 SHE) == -866.0 mV vs Cu/CuSO4 (+316 SHE)
        self.assertAlmostEqual(cp.convert_reference_potential(-800.0, "AGCL", "CSE"), -866.0, places=1)
        self.assertAlmostEqual(cp.shunt_mv_to_amps(75.0, shunt_ohm=0.015), 5.0, places=5)


if __name__ == "__main__":
    unittest.main()
