"""
config.py - every number the model uses, in one place, with where it comes from.

Units: power in kW, energy in kWh, money in Indian rupees (Rs), time step = 1 hour.
Anything marked ASSUMPTION is a reasonable placeholder that the team should
replace with a sourced value (MERC/DERC tariff order, site survey, etc.) before
publishing.
"""
import copy


def default_params():
    p = {}

    # ---- Site / load -------------------------------------------------------
    p['site'] = dict(
        LoadSource='pune2019',  # 'pune2019' = REAL metered load (Prayas eMARC, 43 Pune homes, 2019) | 'delhi_modelled'
        Homes=150,            # size of the residential community (measured average home x Homes)
        # --- used only when LoadSource == 'delhi_modelled' ---
        BaseKW=28.0,          # average non-cooling load (lights, pumps, IT, ...). ASSUMPTION (same scale as the old model)
        CoolCoefKW=0.6,       # cooling load = CoolCoef * (T - Tcomfort)^CoolExp. Calibrated so the hottest hours reach ~55 kW total
        CoolExp=1.3,          # >1 makes cooling rise faster on hotter days (non-linear, Pardo et al. 2002)
        Tcomfort=24.0,        # degC above which air-conditioning starts (ASSUMPTION)
        HeatCoefKW=0.3,       # small winter heating load below 14 degC (ASSUMPTION)
        TempOffset=0.0,       # degC added to every hour (both sources). Pune: extra cooling from the fitted degree-hour slope
        SundayFactor=0.75,    # weekend load is lower
        SaturdayFactor=0.90,
    )

    # ---- Generation ---------------------------------------------------------
    p['gen'] = dict(
        PV_kWp=40.0,          # rooftop solar size. Real output per kWp comes from PVGIS for the same place and year
        Wind_kW=10.0,         # small wind turbine rating (urban wind is weak -> produces very little)
        HubFactor=1.17,       # 10 m wind speed -> 30 m hub height (1/7 power law)
    )

    # ---- Battery ------------------------------------------------------------
    p['battery'] = dict(
        CapacityKWh=50.0,
        CRate=0.25,           # power rating = CRate * capacity (50 kWh -> 12.5 kW)
        SOCmin=0.10, SOCmax=0.95, SOCinitial=0.50,
        EtaCharge=0.95, EtaDischarge=0.95,
        GridChargeTarget=0.90,  # charge from grid up to this SOC in the cheapest tariff hours
        ShaveKW=50.0,           # discharge whenever grid import would go above this (cuts demand charges)
        GridChargeMaxImportKW=35.0,  # grid charging only while total import stays below this (so charging never sets the month's peak)
    )

    # ---- Grid, tariff and backup ------------------------------------------
    p['grid'] = dict(
        Tariff='rule8a',      # 'rule8a' (Electricity Rights of Consumers Amendment Rules 2023) or 'delhi_legacy' or 'flat'
        NormalRate=8.5,       # Rs/kWh normal energy charge. ASSUMPTION - check the MERC (Maharashtra) tariff order
        PeakMultiplier=1.20,  # Rule 8A: C&I peak tariff >= 1.20 x normal
        SolarRebate=0.20,     # Rule 8A: solar-hours tariff >= 20% below normal
        SolarHours=(9, 17),   # 8 solar hours, 09:00-17:00 (as adopted in Maharashtra)
        PeakHours=(18, 24),   # 6 peak hours (Rule 8A: peak hours may not exceed solar hours)
        FeedInRate=3.0,       # Rs/kWh paid for exported solar. ASSUMPTION
        DemandCharge=250.0,   # Rs per kW of the month's highest import, for a single-point bulk connection. ASSUMPTION
        GridMaxKW=70.0,       # sanctioned load / transformer limit; above this diesel must run
    )
    p['diesel'] = dict(MaxKW=20.0, CostPerKWh=28.0,   # ~Rs 90/litre / ~3.2 kWh per litre
                       VoLL=50.0)                     # Rs/kWh penalty for any energy that cannot be served

    # ---- Demand response programme (things the operator DESIGNS) ----------
    p['dr'] = dict(
        UseDR=True,
        # (a) price-based DR: shiftable load moves out of expensive hours every day (energy is conserved)
        ShiftShare=0.08,      # share of non-cooling load that is shiftable (washing, pumping, EV charging...)
        ShiftSaturation=0.40, # full shifting once the peak/cheap price gap reaches 40% of the normal rate
        # (b) incentive-based DR events: air-conditioning is curtailed when the microgrid is stressed
        TriggerKW=50.0,       # call an event when forecast net load is above this
        RampKW=5.0,           # response ramps from 0 to full over this many kW above the trigger (smooth, not if/else)
        AcFlexShare=0.30,     # max share of AC load that can be curtailed in an event
        Participation=0.70,   # share of customers enrolled
        IncentivePerKWh=6.0,  # Rs paid per kWh actually curtailed (Indian AC trial used Rs 6/kWh)
        MaxEventHours=4,      # max event hours per day (the highest-stress hours are chosen)
        EventOnlyInPeak=False,  # if True, events only inside peak-tariff hours
    )

    # ---- Consumer behaviour (things nobody controls, only estimates) ------
    p['behaviour'] = dict(
        ReboundFrac=0.40,     # share of curtailed AC energy that comes back after the event (0 = none, 1 = all)
        ReboundHours=3,       # the rebound is spread over this many hours after the event ends
        OverrideRate=0.25,    # each extra event hour, this share of remaining responders override (IGC trial: 73% -> 45%)
        FatigueRate=0.05,     # response shrinks by this share for every consecutive event day (field evidence: ~0)
        RecoveryRate=0.50,    # on a day without events, half of the lost response comes back
        DiscomfortCost=8.0,   # Rs per kWh of cooling given up (consumer side; not paid by the operator). ASSUMPTION
    )
    return p


def set_param(p, dotted, value):
    """set_param(p, 'dr.TriggerKW', 40) -> returns a modified deep copy."""
    q = copy.deepcopy(p)
    a, b = dotted.split('.')
    q[a][b] = value
    return q
