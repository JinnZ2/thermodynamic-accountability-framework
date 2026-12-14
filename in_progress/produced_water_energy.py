"""Produced water: energy to take care of what the ground held for free (stdlib).

Owner question, voice 2026-12-13 20:4x: "what is the energy to take care of what the ground took care of for free?
And is that charged back to the well?" Wellhead doc §15.13, §15.15, §15.16.

Only the desalting step is sourced; every other step is PENDING and printed as such, never as zero.
"""

M3_PER_BBL = 0.158987                      # exact definition of an oil barrel
OIL_KWH_PER_BBL = 6.1e9 / 3.6e6            # GJ_PER_BBL 6.1 (dcea_money_layer.py) -> ~1,694 kWh

STEPS = {
    # step: (kWh per m3 low, high, source tag, where the contaminant goes)
    "desalting, thermal":        (10.0, 15.0, "SPE print brief art=256: thermal 'as high as 10 to 15 kWh/m3'",
                                  "salt to a dry cake -> landfill; distillate is the only clean output"),
    "oil / solids separation":   (None, None, "PENDING", "oil recovered or burned; solids to disposal"),
    "metals + radium removal":   (None, None, "PENDING", "Ba/Sr/Ra co-precipitate as sulfate sludge = "
                                  "radioactive waste -> special landfill or back down a well"),
    "organics (benzene etc.)":   (None, None, "PENDING", "air-stripped (to air) or onto carbon; only "
                                  "organics can be destroyed (oxidized to CO2)"),
    "crystallizer to dryness":   (None, None, "PENDING", "zero-liquid discharge; more than desalting alone"),
    "residue custody, forever":  (None, None, "PENDING", "the cake and sludge get the §15.10 no-end-date rule"),
}

WATER_OIL_RATIO = {                         # bbl water per bbl oil; PROPOSED until per-well data
    "young well":     (2.0, 4.0),
    "old well":       (20.0, 50.0),
}

PERMIAN_INJECTED_BBL_PER_DAY = 15e6        # Texas Tribune 2024-08-07 quoting UT Austin geologist K. Smye


def per_bbl_water(lo_kwh_m3, hi_kwh_m3):
    return lo_kwh_m3 * M3_PER_BBL, hi_kwh_m3 * M3_PER_BBL


def report():
    L = ["PRODUCED WATER: energy to re-contain what the ground held (desalting sourced; rest PENDING)", ""]
    for step, (lo, hi, tag, goes) in STEPS.items():
        size = f"{lo:g}-{hi:g} kWh/m3" if lo is not None else "PENDING"
        L.append(f"  {step:<26} {size:<16} -> {goes}")
        L.append(f"  {'':<26} [{tag}]")
    lo, hi = per_bbl_water(*STEPS["desalting, thermal"][:2])
    L += ["", f"desalting only: {lo:.2f}-{hi:.2f} kWh per bbl of water; oil holds ~{OIL_KWH_PER_BBL:,.0f} kWh/bbl", ""]
    for name, (wlo, whi) in WATER_OIL_RATIO.items():
        a, b = wlo * lo, whi * hi
        L.append(f"  {name:<11} {wlo:g}-{whi:g} bbl water/bbl oil -> {a:.1f}-{b:.1f} kWh per bbl oil"
                 f" = {a / OIL_KWH_PER_BBL:.2%}-{b / OIL_KWH_PER_BBL:.2%} of the oil's energy (desalting ONLY)")
    gwh_lo = PERMIAN_INJECTED_BBL_PER_DAY * lo / 1e6
    gwh_hi = PERMIAN_INJECTED_BBL_PER_DAY * hi / 1e6
    L += ["", f"scale: Permian ~{PERMIAN_INJECTED_BBL_PER_DAY / 1e6:.0f} million bbl/day injected; desalting all of it"
              f" would take ~{gwh_lo:.0f}-{gwh_hi:.0f} GWh/day, before every PENDING step above",
          "default today: injection (cheapest), so this energy is not spent and not charged; the cost moves to",
          "  pressure, quakes, blowouts through old wells, and the public (wellhead doc §15.16)"]
    return "\n".join(L)


if __name__ == "__main__":
    print(report())
