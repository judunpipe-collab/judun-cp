# -*- coding: utf-8 -*-
"""judun_cp (v2.0.0): Zero-Dependency Analytical Cathodic Protection & AC/DC Mitigation Library.

Implements closed-form equations across 10 corrosion engineering physics domains:
  1. ASTM G57 Wenner 4-Pin Soil Resistivity (Ohm.cm & Ohm.m)
  2. H.B. Dwight (1936), E.D. Sunde (1949) & McCoy Vertical / Horizontal Anode Resistance
  3. Sunde Multi-Anode Mutual-Interference Parallel Groundbed & Auto Multi-Station TRU Sizing
  4. ISO 15589-1 / DNV-RP-F103 Coating Breakdown Factor & Pipeline Current Demand
  5. Faraday Anode Mass & Service Life (DNV-RP-B401, ASTM B843 Mg, ASTM B418 Zn, ASTM A518 Cr-HSCI)
  6. IEC 60228 Temperature-Corrected Loop Copper Cable DC Voltage Drop
  7. ISO 18086 / AMPP NACE SP0177 Induced AC Corrosion Current Density & SSD Decoupler Check
  8. API RP 651 Storage Tank Bottom MMO Titanium Ribbon & Conductor Bar Grid Sizing
  9. EN ISO 12696:2022 Reinforced Concrete MMO Mesh Zone Sizing
  10. AMPP NACE TM0497 / EN 13509 Reference Electrode Matrix Conversion & Shunt Current Diagnostics

Maintained by Cangzhou JUDUN Pipeline Protection Equipment Co., Ltd. (https://www.juduncp.com).
"""

import math

__version__ = "2.0.0"
__author__ = "Cangzhou JUDUN Pipeline Protection Equipment Co., Ltd. (https://www.juduncp.com)"

__all__ = [
    "wenner_soil_resistivity",
    "wenner_soil_resistivity_ohm_m",
    "dwight_vertical_resistance",
    "dwight_horizontal_resistance",
    "sunde_parallel_groundbed",
    "size_iccp_rectifier_station",
    "coating_breakdown_factor",
    "pipeline_current_demand",
    "faraday_anode_mass",
    "anode_service_life_years",
    "cable_loop_voltage_drop",
    "induced_ac_current_density",
    "api651_tank_bottom_mmo_grid",
    "iso12696_concrete_mesh",
    "convert_reference_potential",
    "shunt_mv_to_amps",
]


# 1. ASTM G57 Soil Resistivity
def wenner_soil_resistivity(spacing_m: float, resistance_ohm: float) -> float:
    """Apparent soil resistivity in Ohm.cm via ASTM G57 Wenner 4-pin method (2 * pi * a_cm * R)."""
    return 2.0 * math.pi * (max(0.05, float(spacing_m)) * 100.0) * max(0.0001, float(resistance_ohm))


def wenner_soil_resistivity_ohm_m(spacing_m: float, resistance_ohm: float) -> float:
    """Apparent soil resistivity in Ohm.m via ASTM G57 Wenner 4-pin method (2 * pi * a_m * R)."""
    return 2.0 * math.pi * max(0.05, float(spacing_m)) * max(0.0001, float(resistance_ohm))


# 2. H.B. Dwight (1936), E.D. Sunde (1949) & McCoy Single Anode Resistance
def dwight_vertical_resistance(
    rho_ohm_m: float,
    length_m: float,
    diameter_m: float,
    deep_well: bool = False,
    top_depth_m: float | None = None,
) -> float:
    """Single vertical anode-to-earth resistance (Ohm) per H.B. Dwight (1936) & E.D. Sunde (1949, Eq. 3.31).
    - L/d < 4.0: McCoy compact surface-area equation (0.315 * rho / sqrt(A)).
    - H = 0 (shallow default): [rho / (2*pi*L)] * [ln(8L/d) - 1].
    - H > 0 (deep_well=True defaults to top_depth_m=15.0 m, or explicit top_depth_m):
      exact Sunde half-space buried vertical cylinder mirror-image equation.
    """
    rho = max(0.01, float(rho_ohm_m))
    L = max(0.10, float(length_m))
    d = max(0.005, float(diameter_m))
    if (L / d) < 4.0:
        area = math.pi * d * L + 0.5 * math.pi * (d ** 2)
        return (0.315 * rho) / math.sqrt(area)
    H = max(0.0, float(15.0 if deep_well else 0.0) if top_depth_m is None else float(top_depth_m))
    if H <= 1e-9:
        return (rho / (2.0 * math.pi * L)) * (math.log((8.0 * L) / d) - 1.0)
    img_term = (
        (2.0 * H + 2.0 * L) * math.log(2.0 * H + 2.0 * L)
        + (2.0 * H) * math.log(2.0 * H)
        - 2.0 * (2.0 * H + L) * math.log(2.0 * H + L)
    ) / (2.0 * L)
    return (rho / (2.0 * math.pi * L)) * (math.log((4.0 * L) / d) - 1.0 + img_term)


def dwight_horizontal_resistance(
    rho_ohm_m: float,
    length_m: float,
    diameter_m: float,
    depth_m: float = 1.5,
) -> float:
    """Single horizontal buried anode/ribbon resistance (Ohm) at burial depth h (m) per H.B. Dwight (1936):
    R_h = [rho / (2*pi*L)] * [ln(4L/d) + ln(4L/(2h)) - 2 + (2h/L) - (h/L)^2] for 2h < L.
    """
    rho = max(0.01, float(rho_ohm_m))
    L = max(0.20, float(length_m))
    d = max(0.005, float(diameter_m))
    h = max(0.10, float(depth_m))
    s = 2.0 * h
    term = math.log((4.0 * L) / d) + math.log((4.0 * L) / s) - 2.0 + (s / L) - ((s / (2.0 * L)) ** 2)
    return max(0.001, (rho / (2.0 * math.pi * L)) * term)


# 3. Sunde Multi-Anode Parallel Groundbed & Automatic Multi-Station TRU Sizing
def sunde_parallel_groundbed(
    rho_ohm_m: float,
    n_anodes: int,
    length_m: float = 2.0,
    diameter_m: float = 0.219,
    spacing_m: float = 5.0,
    top_depth_m: float = 0.0,
) -> dict:
    """Parallel vertical groundbed resistance (Ohm) with Sunde mutual crowding interference:
    R_bed = (R_single / N) + [rho / (pi * S)] * ln(0.656 * N) for N >= 2.
    """
    n = max(1, int(n_anodes))
    rho = max(0.01, float(rho_ohm_m))
    s = max(0.5, float(spacing_m))
    r1 = dwight_vertical_resistance(rho, length_m, diameter_m, top_depth_m=top_depth_m)
    if n == 1:
        return {"n_anodes": 1, "r_single_ohm": round(r1, 4), "r_mutual_ohm": 0.0, "r_groundbed_ohm": round(r1, 4), "crowding_factor": 1.0}
    r_mut = max(0.0, (rho / (math.pi * s)) * math.log(0.656 * n))
    r_bed = (r1 / n) + r_mut
    crowding = r_bed / (r1 / n)
    return {
        "n_anodes": n,
        "r_single_ohm": round(r1, 4),
        "r_mutual_ohm": round(r_mut, 4),
        "r_groundbed_ohm": round(r_bed, 4),
        "crowding_factor": round(crowding, 3),
    }


def size_iccp_rectifier_station(
    current_a: float,
    r_groundbed_ohm: float,
    r_cable_ohm: float = 0.15,
    back_emf_v: float = 2.0,
    safety_margin: float = 1.25,
    max_station_v: float = 95.0,
) -> dict:
    """Sizes ICCP Transformer-Rectifier Unit(s) per ISO 15589-1 & safety voltage limits.
    Automatically splits total current across N distributed TRU + groundbed stations whenever single-station
    design DC voltage exceeds max_station_v (default 95 V DC, keeping standard cabinets <= 100 V DC).
    """
    i_tot = max(0.1, float(current_a))
    r_loop = max(0.01, float(r_groundbed_ohm)) + max(0.0, float(r_cable_ohm))
    e_back = max(0.0, float(back_emf_v))
    margin = max(1.0, float(safety_margin))
    v_lim = max(12.0, float(max_station_v))

    v_single_raw = (i_tot * r_loop + e_back) * margin
    n_stations = max(1, math.ceil((i_tot * r_loop * margin) / max(5.0, v_lim - e_back * margin))) if v_single_raw > v_lim else 1
    i_per_st = i_tot / n_stations
    v_per_st = (i_per_st * r_loop + e_back) * margin

    std_v_steps = (12, 18, 24, 30, 36, 48, 50, 60, 75, 80, 100)
    std_a_steps = (5, 10, 15, 20, 30, 40, 50, 60, 80, 100, 150, 200, 300)
    rated_v = next((v for v in std_v_steps if v >= v_per_st), 100)
    rated_a = next((a for a in std_a_steps if a >= i_per_st * margin), math.ceil(i_per_st * margin / 50.0) * 50)
    return {
        "n_stations": n_stations,
        "current_per_station_a": round(i_per_st, 2),
        "design_voltage_per_station_v": round(v_per_st, 2),
        "recommended_rated_v": rated_v,
        "recommended_rated_a": rated_a,
        "suggested_model": f"CPR-HF-{rated_v}V/{rated_a}A (or CPR-SCR-{rated_v}V/{rated_a}A)",
    }


# 4. ISO 15589-1 Coating Breakdown & Pipeline Current Demand
def coating_breakdown_factor(years: float, f_initial: float = 0.005, delta_f_per_yr: float = 0.0006) -> float:
    """Linear coating breakdown factor f_c(t) = f_0 + delta_f * t per ISO 15589-1 / DNV-RP-F103."""
    return min(1.0, max(0.0, float(f_initial)) + max(0.0, float(delta_f_per_yr)) * max(0.0, float(years)))


def pipeline_current_demand(
    od_mm: float,
    length_km: float,
    breakdown_factor: float,
    bare_j_a_m2: float = 0.020,
) -> float:
    """Coated pipeline total CP current demand (Amps DC) per ISO 15589-1."""
    area_m2 = math.pi * (max(10.0, float(od_mm)) / 1000.0) * (max(0.001, float(length_km)) * 1000.0)
    return area_m2 * max(0.0, float(breakdown_factor)) * max(0.0, float(bare_j_a_m2))


# 5. Faraday Anode Mass & Service Life
def faraday_anode_mass(
    current_a: float,
    years: float,
    consumption_kg_a_yr: float = 4.38,
    utilization: float = 0.85,
) -> float:
    """Minimum net sacrificial or impressed anode mass (kg) per DNV-RP-B401 / ISO 15589.
    Typical consumption_kg_a_yr:
      - DNV-RP-B401 Al-Zn-In (2,000 Ah/kg seawater): 4.38 kg/(A.yr)
      - ASTM B843 Magnesium (1,100 Ah/kg soil, 50% eff.): 7.97 kg/(A.yr)
      - ASTM B418 Zinc (780 Ah/kg, 95% eff.): 11.24 kg/(A.yr)
      - ASTM A518 Gr.3 Cr-HSCI: 0.25 kg/(A.yr)
      - ASTM B338 IrO2-Ta2O5 MMO coating: ~0.000001 kg/(A.yr) (1 mg/A.yr)
    """
    return (max(0.0, float(current_a)) * max(0.0, float(years)) * max(0.0, float(consumption_kg_a_yr))) / max(0.1, float(utilization))


def anode_service_life_years(
    net_mass_kg: float,
    current_a: float,
    consumption_kg_a_yr: float = 4.38,
    utilization: float = 0.85,
) -> float:
    """Theoretical anode service life (years) from net alloy mass, output current, and utilization factor."""
    denom = max(1e-6, float(current_a)) * max(1e-9, float(consumption_kg_a_yr))
    return (max(0.0, float(net_mass_kg)) * max(0.1, float(utilization))) / denom


# 6. IEC 60228 Loop Cable DC Voltage Drop
def cable_loop_voltage_drop(csa_mm2: float, one_way_m: float, current_a: float, temp_c: float = 25.0) -> float:
    """Round-trip (2L) copper CP cable DC voltage drop (Volts) per IEC 60228."""
    rho = 0.017241 * (1.0 + 0.00393 * (float(temp_c) - 20.0))
    return max(0.0, float(current_a)) * (2.0 * max(0.0, float(one_way_m)) * rho / max(0.5, float(csa_mm2)))


# 7. ISO 18086 / AMPP NACE SP0177 Induced AC Corrosion Risk & Decoupler Assessment
def induced_ac_current_density(
    v_ac_rms: float,
    rho_ohm_m: float,
    holiday_diameter_mm: float = 11.2838,
) -> dict:
    """Steady-state induced AC current density J_ac (A/m2) at a circular coating holiday per ISO 18086:
    J_ac = (8 * V_ac) / (rho * pi * d), where d = 11.2838 mm corresponds to a 1 cm2 standard coupon holiday.
    Evaluates both ISO 18086 AC corrosion threshold (30 A/m2 strict / 20 A/m2 conservative) and NACE SP0177 15 V rms touch limit.
    """
    v_ac = max(0.0, float(v_ac_rms))
    rho = max(0.05, float(rho_ohm_m))
    d_m = max(0.5, float(holiday_diameter_mm)) / 1000.0
    j_ac = (8.0 * v_ac) / (rho * math.pi * d_m)
    touch_exceeded = v_ac >= 15.0
    if j_ac < 20.0 and not touch_exceeded:
        risk = "LOW (ISO 18086 < 20 A/m2 & NACE SP0177 < 15 V rms)"
        mitigation_required = False
    elif j_ac < 100.0 and not touch_exceeded:
        risk = "MODERATE (20-100 A/m2 — monitor via 1 cm2 AC coupon & maintain CP polarization)"
        mitigation_required = j_ac >= 30.0
    else:
        risk = "HIGH (>= 100 A/m2 or >= 15 V rms — SSD Solid-State Decoupler + Zinc Ribbon Grounding Required)"
        mitigation_required = True
    return {
        "j_ac_a_m2": round(j_ac, 2),
        "touch_limit_15v_exceeded": touch_exceeded,
        "mitigation_required": mitigation_required,
        "risk_classification": risk,
    }


# 8. API RP 651 Above-Ground Storage Tank (AST) Bottom MMO Ribbon Grid Sizing
def api651_tank_bottom_mmo_grid(
    tank_diameter_m: float,
    current_density_ma_m2: float = 15.0,
    ribbon_spacing_m: float = 1.5,
    cond_bar_spacing_m: float = 6.0,
) -> dict:
    """Sizes external storage tank bottom MMO titanium ribbon & perpendicular Ti conductor bar grid per API RP 651."""
    D = max(2.0, float(tank_diameter_m))
    s_rib = max(0.5, float(ribbon_spacing_m))
    s_bar = max(1.5, float(cond_bar_spacing_m))
    area_m2 = 0.25 * math.pi * (D ** 2)
    total_amps = (area_m2 * max(1.0, float(current_density_ma_m2))) / 1000.0
    # Exact chord sum across circular tank pad (analytical equivalent ~ Area / spacing)
    ribbon_m = area_m2 / s_rib
    ti_bar_m = area_m2 / s_bar
    weld_nodes = math.ceil(area_m2 / (s_rib * s_bar))
    return {
        "tank_area_m2": round(area_m2, 2),
        "design_current_a": round(total_amps, 2),
        "mmo_ribbon_length_m": round(ribbon_m, 1),
        "ti_conductor_bar_m": round(ti_bar_m, 1),
        "spot_weld_nodes": weld_nodes,
    }


# 9. EN ISO 12696:2022 Reinforced Concrete MMO Mesh Zone Sizing
def iso12696_concrete_mesh(concrete_m2: float, steel_ratio: float = 0.85, j_steel_ma_m2: float = 15.0) -> dict:
    """EN ISO 12696:2022 reinforced concrete MMO mesh zone current and minimum Ti anode surface (110 mA/m2 limit)."""
    steel_m2 = max(0.0, float(concrete_m2)) * max(0.05, float(steel_ratio))
    zone_amps = (steel_m2 * max(0.1, float(j_steel_ma_m2))) / 1000.0
    min_anode_m2 = zone_amps / 0.110
    return {"rebar_m2": round(steel_m2, 2), "zone_amps": round(zone_amps, 3), "min_anode_m2": round(min_anode_m2, 2)}


# 10. Reference Electrode Potential Conversion & Shunt Current Diagnostics
def convert_reference_potential(mv_reading: float, from_ref: str = "AGCL", to_ref: str = "CSE") -> float:
    """Convert structure potential (mV @ 25 C) between CSE (+316 mV SHE), AGCL (+250 mV SHE seawater),
    AGCL_35M (+205 mV SHE), AGCL_05M (+251 mV SHE), SCE (+242 mV SHE), ZN (-780 mV SHE), and SHE (0 mV).
    """
    offsets_vs_she = {
        "CSE": 316.0,
        "AGCL": 250.0,
        "AGCL_35M": 205.0,
        "AGCL_05M": 251.0,
        "SCE": 242.0,
        "SHE": 0.0,
        "ZN": -780.0,
    }
    e_she = float(mv_reading) + offsets_vs_she[from_ref.upper()]
    return round(e_she - offsets_vs_she[to_ref.upper()], 1)


def shunt_mv_to_amps(mv_reading: float, shunt_ohm: float = 0.01) -> float:
    """Convert millivolt reading across manganin CP shunt to DC Amperes."""
    return (float(mv_reading) / 1000.0) / max(1e-6, float(shunt_ohm))
