"""EKZ's 2026 household tariff, excluding VAT (SRC-021, A-076). CHF/kWh.

Energy: "EKZ Energie Erneuerbar", the household energy product up to 100,000 kWh a year: 13.30 Rp/kWh in January to March and
October to December, 9.00 Rp/kWh in April to September; no daily time windows.
Grid use: "EKZ Netz 400ST", the standard product, 7.95 Rp/kWh at all hours. "EKZ Netz 400WP" (6.45 Rp/kWh) is the option for heat
applications whose flexibility EKZ may steer, "EKZ Netz 400F" (7.50 Rp/kWh) the general option with steering.
Surcharges charged on every imported kWh with or without a community and not discounted by it (StromVV 19h 5): system services 0.27,
power reserve 0.41, solidarised costs 0.05, federal grid surcharge 2.30, cantonal efficiency levy 0.16 Rp/kWh. Fixed monthly charges
(base 3.00, metering 5.00 CHF) are left out, as in the 2023 tariff of A-068.
"""
ENERGY_2026 = {1: 0.133, 2: 0.09, 3: 0.09, 4: 0.133}
GRID_2026 = {'400ST': 0.0795, '400F': 0.0750, '400WP': 0.0645}
SURCHARGES_2026 = 0.0027 + 0.0041 + 0.0005 + 0.0230 + 0.0016


def energy_by_quarter():
    return [ENERGY_2026[k] for k in (1, 2, 3, 4)]
