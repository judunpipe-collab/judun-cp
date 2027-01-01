# `judun-cp` (v2.0.1) — Impressed Current, Galvanic Anode, Cathodic Protection & AC Mitigation Engineering Library

**Zero-dependency Python 3.9+ engineering library** for **impressed current cathodic protection (ICCP)**, **galvanic sacrificial anode sizing**, and **pipeline corrosion control**, implementing analytically verified closed-form equations across **10 corrosion & cathodic protection physics domains** (`ISO 15589-1/2`, `AMPP/NACE SP0169`, `AMPP/NACE SP0177`, `ISO 18086`, `DNV-RP-B401`, `API RP 651`, `EN ISO 12696:2022`, `ASTM G57`, `IEC 60228`, and `H.B. Dwight / E.D. Sunde`).

Maintained by the Corrosion & Power Electronics Engineering Desk at **Cangzhou JUDUN Pipeline Protection Equipment Co., Ltd.** ([https://www.juduncp.com/en](https://www.juduncp.com/en)).

## Installation

```bash
# Install from PyPI:
pip install judun-cp

# Or install directly via official universal Wheel (.whl):
pip install https://www.juduncp.com/static/packages/judun_cp-2.0.0-py3-none-any.whl
```

## Quick Start (Python API & CLI)

```python
import judun_cp as cp

# 1. Sunde 8-anode vertical MMO canister groundbed + automatic <=95V TRU station sizing
bed = cp.sunde_parallel_groundbed(rho_ohm_m=25.0, n_anodes=8, length_m=2.0, diameter_m=0.219, spacing_m=5.0)
tru = cp.size_iccp_rectifier_station(current_a=24.0, r_groundbed_ohm=bed["r_groundbed_ohm"], r_cable_ohm=0.18)

# 2. ISO 18086 / AMPP SP0177 HVAC pipeline induced AC corrosion current density & SSD decoupler check
ac_eval = cp.induced_ac_current_density(v_ac_rms=16.5, rho_ohm_m=20.0)

# 3. API RP 651 storage tank bottom MMO titanium ribbon & conductor bar grid
tank = cp.api651_tank_bottom_mmo_grid(tank_diameter_m=48.0, current_density_ma_m2=15.0)

# 4. Seawater Ag/AgCl (+250 mV SHE) -> Cu/CuSO4 CSE (+316 mV SHE) conversion
e_cse_mv = cp.convert_reference_potential(-805.0, from_ref="AGCL", to_ref="CSE")
```

Command-line interface:

```bash
python -m judun_cp groundbed --rho 25 --anodes 8 --spacing 5 --amps 24
python -m judun_cp ac-risk --vac 16.5 --rho 20
python -m judun_cp ref-convert --mv -805 --from-ref AGCL --to-ref CSE
```

## Engineering Resources & Hardware Specification Submittals

- **API Documentation & Dataset Benchmarks**: https://www.juduncp.com/en/python-docs
- **44 Interactive Web CP Calculators**: https://www.juduncp.com/en/tools
- **ICCP Transformer-Rectifiers & Switch-Mode IGBT Potentiostats (`CPR-SCR` / `CPR-HF`)**: https://www.juduncp.com/en/products/cathodic-protection-rectifier | https://www.juduncp.com/en/products/potentiostat
- **MMO Coated Titanium Tubular, Deep-Well, Canister & API 651 Tank-Bottom Ribbon Anodes**: https://www.juduncp.com/mmo-tubular-anode | https://www.juduncp.com/en/products/flexible-anode
- **High-Silicon Cast Iron (Cr-HSCI ASTM A518 Gr.3) Tubular & Rod Anodes**: https://www.juduncp.com/en/products/hsci-tubular-anode
- **17 lb & 32 lb Prepackaged Magnesium, Offshore Al-Zn-In & Extruded Zinc Ribbon Anodes**: https://www.juduncp.com/en/products/magnesium | https://www.juduncp.com/en/products/aluminum-sacrificial-anode | https://www.juduncp.com/en/products/zinc-ribbon
- **Solid-State DC Decouplers (`SSD`), 100 kA Isolating Spark Gaps & Polarized Drainage**: https://www.juduncp.com/solid-state-decoupler | https://www.juduncp.com/isolating-spark-gap
- **30-Year Permanent `Cu/CuSO4` & Seawater `Ag/AgCl` Reference Electrodes, CP Test Stations & SS316L Junction Boxes**: https://www.juduncp.com/en/products/permanent-cse-reference | https://www.juduncp.com/en/products/silver-chloride-reference | https://www.juduncp.com/en/products/test-post | https://www.juduncp.com/en/products/anode-junction
- **15g Pipeline Exothermic Welding Powder Charges, Graphite Molds & 16-Section SDS**: https://www.juduncp.com/en/products/weld-metal
- **NOC & DoD Standards Compliance Matrix (`SAES-X-400`, `ADNOC AGES`, `UFC 3-570-01`, `AWWA C105`)**: https://www.juduncp.com/en/standards
- **42 Editable AutoCAD (`.DXF`) Drawings & CSI 26 42 00 Word (`.DOCX`) Specs**: https://www.juduncp.com/en/drawings
- **CERN Zenodo Open-Access Engineering DOI**: https://doi.org/10.5281/zenodo.24520448
