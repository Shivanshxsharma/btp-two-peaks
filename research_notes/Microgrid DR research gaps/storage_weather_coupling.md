# DR × Battery Storage × Weather/Temperature Coupling in Microgrids (2015–2026)

Scope note: about 20 search/fetch calls (searched 2026-11-19). Most ScienceDirect/IEEE/Nature full texts returned 403 or empty pages, so many details below come from abstracts or search snippets. Each record says what was verified. "UNVERIFIED" means I did not see it in a primary page this session. DOIs given as "from URL" are taken from the publisher URL pattern (Nature: 10.1038/<article id>; Springer: the DOI is in the URL; MDPI: 10.3390/enVVIIAAAA). DOIs marked "from memory" were not confirmed this session and must be checked before citing. Where I saw only a ScienceDirect PII, I give the PII and no DOI.

Flag legend for the inventory: Bat = battery; Deg = battery degradation cost; T-flex = temperature-dependent DR flexibility; MD = multi-day/seasonal/weather-scenario analysis; Reb = rebound; Fat = DR fatigue; GSA = global sensitivity/uncertainty analysis; DRp = DR program parameters varied; IN = India/tropical context. Y = yes, N = no or not evident, ? = could not tell from the abstract or snippet.

---

## Q0. Paper inventory (master table)

### Takeaway
The literature has many papers that include DR and a battery in one microgrid optimisation. It has very few that measure how the two interact (substitution or complementarity), how DR value changes with degradation cost, or how DR value varies jointly with weather and storage. Temperature-dependent flexibility is well developed for TCL aggregations (virtual-battery and polytope models), but it is rarely linked to microgrid dispatch that also includes a battery.

### Cited Findings (inventory)

| # | Citation (authors, title, venue, year) | DOI / URL | Method | Bat | Deg | T-flex | MD | Reb | Fat | GSA | DRp | IN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Zia M.F., Elbouchikhi E., Benbouzid M., "Optimal operational planning of scalable DC microgrid with demand response, islanding, and battery degradation cost considerations," *Applied Energy* 237:695–707, 2019 | PII S0306261919300406, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0306261919300406); [EconPapers](https://econpapers.repec.org/article/eeeappene/v_3a237_3ay_3a2019_3ai_3ac_3ap_3a695-707.htm); DOI not verified | Optimisation EMS (MILP per snippet, UNVERIFIED); regression models of Li-ion degradation vs temperature and DoD; price DR plus an islanding-responsive DR incentive | Y | Y (temperature + DoD of the *battery*) | N | ? | N | N | N | ? | N |
| 2 | Gasca M.V., Ibáñez F., Pozo D., "Flexibility quantification of thermostatically controlled loads for demand response applications," *Electric Power Systems Research*, 2021 | 10.1016/j.epsr.2021.107592 (per search snippet); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0378779621005733); [RG](https://www.researchgate.net/publication/355094612_Flexibility_quantification_of_thermostatically_controlled_loads_for_demand_response_applications) | Empirical CDFs of available TCL power flexibility; validated with UK National Grid demand and same-region temperature data; two anti-synchronisation controllers | N | N | Y | Y? (real time series; extent UNVERIFIED) | ? | N | N (probabilistic, not GSA) | Y (temperature limits, fleet size) | N |
| 3 | Gasca M.V. et al., likely title "Ambient Temperature Impact on the Aggregated Demand Response Flexibility in Microgrids," IEEE PowerTech (Madrid, virtual), 2021 | 10.1109/PowerTech46648.2021.9495004 resolves to [IEEE Xplore 9495004](https://ieeexplore.ieee.org/document/9495004/) (the DOI resolves; the page rendered empty). The title comes from a June 2021 ResearchGate listing seen in a snippet; the link between title and DOI is UNVERIFIED | Aggregated TCL flexibility vs ambient temperature, in a microgrid (UNVERIFIED) | ? | N | Y | ? | ? | N | ? | ? | N |
| 4 | Hao H., Sanandaji B.M., Poolla K., Vincent T.L., "Aggregate flexibility of thermostatically controlled loads," *IEEE Trans. Power Systems* 30(1):189–198, 2015 | 10.1109/TPWRS.2014.2328865 (from memory, UNVERIFIED); [RG](https://www.researchgate.net/publication/266477850_Aggregate_Flexibility_of_Thermostatically_Controlled_Loads) | Virtual-battery model of a TCL population. Its energy/power bounds depend on ambient temperature and setpoint (from background knowledge, UNVERIFIED this session) | N (TCL as a "virtual battery") | N | Y | N | N | N | N | Y | N |
| 5 | Zhao L., Zhang W., Hao H., Kalsi K., "A geometric approach to aggregate flexibility modeling of thermostatically controlled loads," *IEEE Trans. Power Systems*, 2017 | [arXiv 1608.04422](https://arxiv.org/pdf/1608.04422); journal DOI not verified | Individual TCL flexibility as a polytope; aggregate = Minkowski sum; reports that ambient temperature has a significant impact on aggregate flexibility | N | N | Y | N | N | N | N | Y | N |
| 6 | Martín-Crespo et al., "Aggregated demand flexibility prediction of residential thermostatically controlled loads and participation in electricity balance markets," *Int. J. Energy Research*, 2025 | 10.1155/er/8819201 ([Wiley](https://onlinelibrary.wiley.com/doi/full/10.1155/er/8819201)); [arXiv 2308.04853](https://arxiv.org/pdf/2308.04853) | Predicts aggregate TCL flexibility; notes TCLs do not operate when ambient temperature is outside the safety band (heating above, cooling below) | N | N | Y | ? | ? | N | N | ? | N |
| 7 | (authors not captured) "Reach and hold flexibility characterization and trade-off analysis for aggregations of TCLs," arXiv, 2024 | [arXiv 2405.12444](https://arxiv.org/html/2405.12444v1) | Setpoint modulation of a TCL population; reach/hold trade-off | N | N | Y | ? | ? | N | N | Y | N |
| 8 | (authors not captured) "Aggregate flexibility of TCLs using generalized polymatroids," arXiv, 2025 | [arXiv 2504.00484](https://arxiv.org/pdf/2504.00484) | g-polymatroid inner approximations of flexibility sets | N | N | Y | N | N | N | N | N | N |
| 9 | Roberts M.J., Zhang S., Yuan E., Jones J., Fripp M., "Using temperature sensitivity to estimate shiftable electricity demand: implications for power system investments and climate change," arXiv 2021; *iScience* 2022 per DOI on the arXiv page | 10.1016/j.isci.2022.104940 (listed on arXiv page; journal not confirmed); [arXiv 2109.00643](https://arxiv.org/abs/2109.00643) | Econometric temperature-sensitive share of hourly demand in 31 US regions, then simulated shifting via thermal storage, with and without interregional transmission | N (framed as an alternative to centralised storage) | N | Y | Y (multi-year hourly weather) | N | N | N | Y (share shifted) | N |
| 10 | (authors not captured) "Quantifying seasonal demand-side flexibility in residential air conditioning under diverse control strategies," *Energy and Buildings*, 2025 | PII S037877882501494X, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S037877882501494X) | Building simulation; seasonal heating/cooling flexibility; finds appliance power, envelope and infiltration significantly affect it | N | N | Y | Y (seasonal) | ? | N | ? | Y (control strategies) | ? |
| 11 | (authors not captured) "A Bayesian–physics integrated optimization framework for flexible building cooling under heatwave conditions," *Energy and Buildings*, 2025 | PII S037877882501196X, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S037877882501196X) | Bayesian + physics optimisation; precooling and setpoint changes under heatwaves | N | N | Y | Y? (heatwave scenarios) | ? | N | Y? (Bayesian) | Y | ? |
| 12 | (authors not captured) "Flexible energy utilization potential of demand response oriented photovoltaic direct-driven air-conditioning system with energy storage," *Energy and Buildings*, 2024 | PII S0378778824009344, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0378778824009344) | Simulation; 45.2% peak-power reduction; flexibility limited by high ambient temperature or insufficient AC capacity | Y? (storage type UNVERIFIED: battery vs thermal) | N | Y | ? | ? | N | N | ? | ? |
| 13 | (authors not captured) "Cooling management and control of buildings for unlocking demand flexibility: a comprehensive review…," *Renewable and Sustainable Energy Reviews*, 2025 | PII S1364032125008135, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1364032125008135) | Review; AC DR typically about 5–40% peak-load flexibility, often limited and comfort-compromising (per snippet; attribution to this review is likely but not certain) | N | N | Y | – | Y (discussed) | ? | – | – | ? |
| 14 | (authors not captured) "An integrated evaluation method for multiple flexible regulation strategies of air conditioning load accounting for demand response costs," *Building Simulation*, 2026 | [Springer s12273-026-1408-1](https://link.springer.com/article/10.1007/s12273-026-1408-1); DOI from URL: 10.1007/s12273-026-1408-1 | Office buildings in high-temperature regions. A snippet reports about 60% peak shaving from raising indoor temperature, with rebound up to 85%. ATTRIBUTION UNVERIFIED: the snippet's source link was blank, and this is the most likely match | N | N | Y | ? | Y | N | N | Y | ? (hot regions; probably China) |
| 15 | (authors not captured) "A probabilistic framework for effective battery energy storage sizing in microgrids with demand response," *Scientific Reports*, 2026 | DOI from URL: 10.1038/s41598-026-35145-w ([Nature](https://www.nature.com/articles/s41598-026-35145-w)); full text not accessible | Probabilistic BESS sizing with incentive-based DR; studies how DR changes optimal BESS size | Y | ? | ? | Y? (probabilistic) | ? | ? | Y? (uncertainty) | Y? | ? |
| 16 | (authors not captured) "Optimizing battery energy storage system for campus micro grid: economic and environmental benefits of strategic sizing," *Journal of Energy Storage*, 2025 | PII S2352152X25016184, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S2352152X25016184) | BESS sizing with flexible loads treated as a substitute for storage. Residential flexible-load participation cut required storage by 36.6% and daily operating cost by 29.7% under fixed pricing (per snippet) | Y | ? | N? | ? | ? | N | ? | Y? | ? |
| 17 | (authors not captured) "Sizing optimization for island microgrid with pumped storage system considering demand response," *J. Modern Power Systems and Clean Energy*, 2017/2018 | DOI from URL: 10.1007/s40565-017-0349-1 ([Springer](https://link.springer.com/article/10.1007/s40565-017-0349-1)) | Co-sizing pumped storage + DR. DR lowers the storage system's cost; DR's cost-saving effect for the battery scheme is modest (about 9%) at higher load levels (per snippet) | Y (pumped storage + battery scheme) | ? | N | ? | N | N | N | Y? (load levels) | N |
| 18 | (authors not captured) "Supporting data center grid integration via co-optimized battery energy storage sizing and capacity allocation," arXiv, 2026 | [arXiv 2611.09001](https://arxiv.org/html/2611.09001) | Co-optimises BESS power/energy across DR, smoothing and voltage support. DR needs substantially more energy capacity, and a budget limit constrains all services | Y | ? | N | ? | N | N | ? | ? | N |
| 19 | (authors not captured) "Impact analysis of battery energy storage system and demand response in microgrid," *Energies* 19(21):5105, 2026 | DOI from URL: 10.3390/en19215105 ([MDPI](https://www.mdpi.com/1996-1073/19/21/5105)) | IEEE 33-bus; joint DG/BESS placement and sizing with DR | Y | ? | N | ? | ? | N | ? | ? | ? |
| 20 | (authors not captured) "Demand response for variable renewable energy integration: a proposed approach and its impacts," *Energy*, 2020 | PII S0360544220303121, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0360544220303121) (403) | System model. Frames DSM as a complement to storage, transmission and curtailment; marginal value of incremental DR plateaus as DR penetration rises (per snippet) | Y? | N | N | Y? | ? | N | N | Y (DR penetration) | N |
| 21 | NREL / Greening the Grid, "The role of storage and demand response," 2015 | [NREL fy15osti/63041](https://docs.nrel.gov/docs/fy15osti/63041.pdf); [GtG page](https://greeningthegrid.org/integration-in-depth/demand-response-and-storage) | Policy brief. DR and storage become increasingly important and cost-effective at very high wind/solar shares; storage needs depend strongly on other flexibility deployed | Y | N | N | – | – | – | – | – | Y (GtG is aimed at developing countries incl. India) |
| 22 | US DOE, "Demand Response and Energy Storage Integration Study," DOE-EE-1282, March 2016 | [energy.gov PDF](https://www.energy.gov/sites/prod/files/2016/03/f30/DOE-EE-1282.pdf) | Multi-lab study of the operational value of DR and storage and of increments of each. PDF fetched but could not be text-parsed; contents UNVERIFIED | Y | ? | ? | Y? | ? | ? | ? | Y? | N |
| 23 | (likely Brown T., Reichenberg L.; UNVERIFIED) "Decreasing market value of variable renewables can be avoided by policy action," arXiv 2020 | [arXiv 2002.05209](https://arxiv.org/pdf/2002.05209) | Capacity-expansion model. Flexible demand and storage raise prices when VRE is abundant and lower them when scarce; market value plateaus once storage and transmission exist | Y | N | N | Y (full-year) | N | N | N | ? | N |
| 24 | (authors not captured) "Two-stage microgrid resilience and battery life-aware planning and operation for cyclone prone areas in India," *Sustainable Cities and Society*, 2025 | PII S2210670725001672, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S2210670725001672) | Two-stage planning + MPC operation, Odisha coastal village; load-shifting DR; 780 kWh Li-ion; expected battery life 15.5 years under resilient operation with DR (per snippet) | Y | Y (battery-life-aware) | N | Y? (cyclone scenarios) | ? | N | ? | ? | Y |
| 25 | (authors not captured) "Smart energy management for revenue optimization and grid independence in an Indian RDS," *Energy Conversion and Management: X* (inferred from PII prefix 2590-1745), 2025 | PII S259017452500087X, [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S259017452500087X) | Indian residential distribution system; AC + water-heater simulation, about 25% peak reduction; scalability unresolved | ? | ? | ? | ? | ? | N | ? | ? | Y |
| 26 | (authors not captured) "Integrated energy scheduling for grid-connected microgrids using battery degradation-aware optimization and coordinated control strategies," *Scientific Reports*, 2025 | DOI from URL: 10.1038/s41598-025-28469-6 ([Nature](https://www.nature.com/articles/s41598-025-28469-6)) | Building-level microgrid. Degradation-aware EMS cut combined annual energy + degradation cost by 3% vs a wear-agnostic EMS. Models DR as a storage-like resource with a capacity allocation | Y | Y | N? | Y (annual) | ? | N | ? | ? | ? |
| 27 | (authors not captured) "Advanced genetic algorithm for optimal microgrid scheduling considering solar and load forecasting, battery degradation, and demand response dynamics," 2024 (venue UNVERIFIED) | [RG 381161529](https://www.researchgate.net/publication/381161529_Advanced_Genetic_Algorithm_for_Optimal_Microgrid_Scheduling_Considering_Solar_and_Load_Forecasting_Battery_Degradation_and_Demand_Response_Dynamics) | GA; objective includes degradation cost and DR penalties; 14.22% electricity-cost reduction; no no-degradation baseline reported | Y | Y | N | ? | ? | N | N | ? | ? |
| 28 | (authors not captured) "An improved sinh cosh optimizer for optimal scheduling of a microgrid with multi-energy resources and storage considering different weather conditions," *Scientific Reports*, 2026 | DOI from URL: 10.1038/s41598-026-44838-1 ([Nature](https://www.nature.com/articles/s41598-026-44838-1)) | Metaheuristic; sunny/cloudy/rainy scenarios with storage and DR; only slight cost/emission rise on extra dispatchable reliance | Y | ? | N | Y (3 weather days) | ? | N | N | ? | ? |
| 29 | (authors not captured) "An intelligent incentive-based demand response program for exhaustive environment constrained techno-economic analysis of microgrid system," *Scientific Reports*, 2025 | DOI from URL: 10.1038/s41598-025-85175-z ([Nature](https://www.nature.com/articles/s41598-025-85175-z)) | Incentive-based DR in a microgrid techno-economic model | ? | ? | N | ? | ? | N | ? | Y? | ? |
| 30 | (authors not captured) "Quantitative analysis of demand response using thermostatically controlled loads," arXiv, 2021 | [arXiv 2110.12345](https://arxiv.org/pdf/2110.12345) | 200-house microgrid with RC thermal models, 10°F deadband, two BESS units; HVAC DR coordinated with BESS | Y | N | Y | ? | ? | N | N | Y? | N |
| 31 | (authors not captured) "Demand response optimization MILP framework for microgrids with DERs," arXiv, 2025 | [arXiv 2502.08764](https://arxiv.org/pdf/2502.08764) | MILP; PV + battery + DR; savings 13.1–38.0% across seven operational scenarios; no Sobol/GSA | Y | ? | N | Y (7 scenarios) | ? | N | N | Y? | ? |
| 32 | (authors not captured) "Development of an energy management system for a renewable energy community and performance analysis via global sensitivity analysis," 2023 (venue UNVERIFIED) | [RG 367143948](https://www.researchgate.net/publication/367143948_Development_of_an_Energy_Management_System_for_a_Renewable_Energy_Community_and_Performance_Analysis_via_Global_Sensitivity_Analysis) | EMS with BESS; variance-based GSA over forecast-input uncertainty | Y | ? | N | ? | N | N | Y | N? | N |
| 33 | (authors not captured) "Global sensitivity and uncertainty analysis of the levelised cost of storage (LCOS) for solar-PV-powered cooling," ~2021 (venue UNVERIFIED) | [RG 348899105](https://www.researchgate.net/publication/348899105_Global_sensitivity_and_uncertainty_analysis_of_the_levelised_cost_of_storage_LCOS_for_solar-PV-powered_cooling) | Morris + Sobol GSA; dominant LCOS driver is battery lifetime | Y | Y (lifetime) | ? (cooling load) | ? | N | N | Y | N | ? |
| 34 | (authors not captured) "Robust design optimization of a renewable-powered demand with energy storage using imprecise probabilities," ~2021 (venue UNVERIFIED) | [RG 349360800](https://www.researchgate.net/publication/349360800_Robust_design_optimization_of_a_renewable-powered_demand_with_energy_storage_using_imprecise_probabilities) | Robust design; Sobol index of electricity demand about 0.38 | Y | ? | N | ? | N | N | Y | N | N |
| 35 | (Chinese-language) "基于全局灵敏度分析的综合能源设备响应价值量化方法" [Quantifying the response value of integrated-energy equipment via global sensitivity analysis], *J. Shanghai Jiao Tong University*, ~2024 | 10.16183/j.cnki.jsjtu.2023.590 ([SJTU](https://xuebao.sjtu.edu.cn/CN/10.16183/j.cnki.jsjtu.2023.590)) | Sobol GSA of device efficiency parameters vs cost, user satisfaction, energy utilisation and electricity-substitution rate in DR of an integrated energy system | ? | ? | N | ? | N | N | Y | ? | N |
| 36 | (authors not captured) "Large-scale demonstration of precise demand response provided by residential heating systems," arXiv, 2018 | [arXiv 1806.07670](https://arxiv.org/pdf/1806.07670) | Field demo with more than 300 heat pumps; flexibility estimated from meter data + outdoor air temperature | N | N | Y | Y (field) | ? | N | N | ? | N |
| 37 | (authors not captured) "Transactive control of air conditioning loads for mitigating microgrid tie-line power fluctuations," arXiv, 2017 | [arXiv 1701.02902](https://arxiv.org/pdf/1701.02902) | Transactive AC control in a microgrid | N | N | Y | ? | ? | N | N | ? | N |

Background references not re-verified this session (check before citing):
- Zerrahn A., Schill W.-P., "Long-run power storage requirements for high shares of renewables: review and a new model," *Renewable and Sustainable Energy Reviews* 79:1518–1534, 2017. DOI 10.1016/j.rser.2016.11.098 is from memory, UNVERIFIED. Known as a storage-vs-DSM substitution result at system scale.
- Pardo A., Meneu V., Valor E., "Temperature and seasonality influences on Spanish electricity load," *Energy Economics* 24(1):55–70, 2002 (already in the team's plan; not re-checked).

### Inferences
- The modelling stack the team plans (day-ahead MILP + battery degradation + temperature-dependent DR + non-linear temperature–load) is present in the literature only in pieces. No single paper in this sweep combines all four and then studies which inputs drive DR value.

### Gaps
- Author lists for most 2024–2026 papers could not be captured because publisher pages returned 403. Fill them from Crossref or Scopus before citing.

---

## Q1. Are DR and batteries substitutes or complements for cost saving / peak shaving in microgrids?

### Takeaway
Microgrid sizing papers mostly find substitution: DR lowers the optimal or required battery size and the system cost. System-level studies describe DR as a complement to storage, with diminishing marginal value as total flexibility grows. No paper found here estimates a formal interaction term (cross-partial, Sobol second-order index, or marginal value of DR as a function of battery size).

### Cited Findings
- Residential flexible-load participation cut required storage capacity by 36.6% and daily operating cost by 29.7% under fixed pricing in a campus microgrid sizing study, which explicitly treats flexible loads as a substitute for storage — [J. Energy Storage 2025](https://www.sciencedirect.com/science/article/abs/pii/S2352152X25016184)
- In an island microgrid with pumped storage, DR reduces the storage system's cost. DR's cost-saving effect for the battery scheme was modest (about 9%) at higher load levels, which suggests DR's marginal value shrinks once storage is present — [Springer JMPSCE](https://link.springer.com/article/10.1007/s40565-017-0349-1)
- A 2026 probabilistic BESS-sizing framework includes incentive-based DR and studies how DR changes optimal BESS size; numbers not accessible — [Scientific Reports 2026](https://www.nature.com/articles/s41598-026-35145-w)
- When one BESS serves DR, smoothing and voltage support, DR needs substantially more energy capacity, and a limited budget constrains all services. Here DR competes for the battery's capacity rather than substituting for it — [arXiv 2611.09001](https://arxiv.org/html/2611.09001)
- At system level, the marginal value of incremental DR plateaus as DR penetration rises, and DSM is framed as a complement to storage, transmission and curtailment — [Energy 2020](https://www.sciencedirect.com/science/article/abs/pii/S0360544220303121)
- Storage needs depend strongly on the amount of other flexibility deployed. DR shifts demand to high-wind/low-load hours, while storage stores excess wind, so the two overlap functionally — [NREL Greening the Grid 2015](https://docs.nrel.gov/docs/fy15osti/63041.pdf)
- Once transmission and storage are present, VRE market value plateaus, and flexible demand and storage both raise prices in VRE-abundant hours. This is consistent with diminishing returns between flexibility types — [arXiv 2002.05209](https://arxiv.org/pdf/2002.05209)
- Shifting about half of temperature-sensitive demand could remove about three-quarters of within-day, within-region demand variability, presented as an alternative to costly centralised storage and as complementary to interregional transmission — [Roberts et al., arXiv 2109.00643](https://arxiv.org/abs/2109.00643)
- Analogous complement/substitute frameworks exist for storage vs transmission (Energy Economics, [ScienceDirect S0140988318304237](https://www.sciencedirect.com/science/article/abs/pii/S0140988318304237)) and for solar vs storage ([arXiv 2610.40650](https://arxiv.org/html/2610.40650)). I found none applied to DR vs storage.

### Inferences
- The likely structure is this. DR and the battery substitute for each other in peak shaving and in arbitrage across the same hours. They complement each other when the battery is energy-limited (DR stretches the effective duration) or when there is renewable surplus to absorb. Under greedy dispatch where renewables never exceed load, the surplus-absorption channel cannot appear. That fits the team's zero interaction.
- A clean result would be the marginal value of DR as a function of battery capacity: ∂²Cost/∂DRcap∂E_bat, or a second-order Sobol index. It would be a novel contribution.

### Gaps
- Searched "DR storage substitutes complements marginal value", "co-optimized sizing DR battery", and "DR value vs battery size interaction". I found no microgrid paper that reports a cross-partial or interaction effect between DR capacity and battery capacity, or that reports DR value at several battery sizes as a curve. The DOE 2016 integration study may contain incremental-value comparisons, but its PDF could not be parsed (UNVERIFIED).

---

## Q2. How does battery degradation cost change the value of DR?

### Takeaway
Degradation cost and DR are often in the same objective, starting with Zia et al. 2019. But no paper found here runs a with/without-degradation comparison that isolates the change in DR value. That question is open.

### Cited Findings
- Zia et al. (2019) combine regression models of Li-ion degradation (temperature and DoD effects) with price DR and an islanding-responsive DR incentive that encourages load shifting during scheduled tie-line maintenance — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0306261919300406); [ResearchGate](https://www.researchgate.net/publication/330142356_Optimal_Operational_Planning_of_Scalable_DC_Microgrid_with_Demand_Response_Islanding_and_Battery_Degradation_Cost_Considerations)
- A summary of Zia et al. reports about a 10% operating-cost reduction from DR in that model, with no degradation-free counterfactual for the DR effect (snippet-level, UNVERIFIED) — [ResearchGate](https://www.researchgate.net/publication/330142356_Optimal_Operational_Planning_of_Scalable_DC_Microgrid_with_Demand_Response_Islanding_and_Battery_Degradation_Cost_Considerations)
- A degradation-aware microgrid EMS cut combined annual energy + degradation cost by 3% vs a wear-agnostic EMS; the DR component is not isolated — [Scientific Reports 2025](https://www.nature.com/articles/s41598-025-28469-6)
- A GA scheduling paper includes degradation cost and DR penalties (14.22% cost reduction) but reports no no-degradation baseline — [ResearchGate 381161529](https://www.researchgate.net/publication/381161529_Advanced_Genetic_Algorithm_for_Optimal_Microgrid_Scheduling_Considering_Solar_and_Load_Forecasting_Battery_Degradation_and_Demand_Response_Dynamics)
- An Indian (Odisha) cyclone-prone microgrid uses battery-life-aware planning with load-shifting DR and reports 15.5 years expected battery life under resilient operation with DR — [Sustainable Cities and Society 2025](https://www.sciencedirect.com/science/article/abs/pii/S2210670725001672)
- In a Sobol GSA of LCOS for PV-powered cooling, battery lifetime is the dominant driver — [ResearchGate 348899105](https://www.researchgate.net/publication/348899105_Global_sensitivity_and_uncertainty_analysis_of_the_levelised_cost_of_storage_LCOS_for_solar-PV-powered_cooling)

### Inferences
- Mechanism (my reasoning, not sourced): a per-cycle or per-kWh-throughput wear cost raises the effective marginal cost of battery shifting. That makes load-side shifting relatively more valuable, so degradation should increase DR's value when the battery is present (more complementarity, less substitution). The size of this effect should grow with the wear-cost parameter and with cycling depth.
- Temperature also enters battery degradation (Zia et al. include it). So hot climates couple weather to DR value through two channels: AC-load flexibility and battery ageing. That two-channel coupling is not studied jointly in anything found here.

### Gaps
- Searched "battery degradation demand response value with and without degradation", "Zia 2019 successors", and "degradation-aware microgrid DR". I found no study reporting DR value (Δcost from enabling DR) both with and without degradation cost, and no sweep of the degradation cost coefficient against DR value. Forward citations of Zia et al. 2019 (Google Scholar "cited by") were not enumerated, because there was no tool access to the citation graph.

---

## Q3. Temperature/weather-dependent DR flexibility (TCLs, AC DR in hot climates, heatwaves, non-linearity)

### Takeaway
Temperature dependence of TCL flexibility is well established. It is modelled as (a) a virtual battery whose power and energy bounds depend on ambient temperature, (b) polytope or g-polymatroid sets built from RC thermal models, or (c) empirical, data-driven distributions (Gasca et al.). For cooling, flexibility generally rises with outdoor temperature because there is more AC load to curtail. But it is capped by AC capacity and comfort at extreme heat, and rebound is large.

### Cited Findings
- Ambient temperature has a significant impact on aggregate TCL flexibility. Individual TCL feasible power profiles are polytopes, and the aggregate is their Minkowski sum — [Zhao et al., arXiv 1608.04422](https://arxiv.org/pdf/1608.04422)
- The virtual-battery representation keeps thermal parameters and temperature bounds explicit (Hao et al. 2015 line of work) — [ResearchGate](https://www.researchgate.net/publication/266477850_Aggregate_Flexibility_of_Thermostatically_Controlled_Loads)
- Gasca et al. quantify TCL flexibility using empirical CDFs validated against UK National Grid demand and temperature data. Small relaxations of temperature limits increase flexibility. Load heterogeneity matters. Flexibility gains taper after several hundred TCLs. Existing aggregate controllers induce synchronisation — [EPSR 2021](https://www.sciencedirect.com/science/article/abs/pii/S0378779621005733)
- TCLs do not operate when ambient temperature is above the safety band for heating or below it for cooling, so availability switches off by season and device type — [arXiv 2308.04853](https://arxiv.org/pdf/2308.04853)
- Heatwaves sharply raise building AC demand; precooling and setpoint changes are promising levers — [Energy and Buildings 2025](https://www.sciencedirect.com/science/article/abs/pii/S037877882501196X)
- AC flexibility is limited by high ambient temperature or inadequate AC capacity; a PV-driven AC system with storage still cut peak power by 45.2% — [Energy and Buildings 2024](https://www.sciencedirect.com/science/article/abs/pii/S0378778824009344)
- Typical AC DR potential is about 5–40% of peak load, often compromising comfort (review snippet) — [RSER 2025](https://www.sciencedirect.com/science/article/abs/pii/S1364032125008135)
- In high-temperature-region offices, raising indoor setpoint gave about 60% peak shaving with rebound up to 85% (attribution UNVERIFIED; likely) — [Building Simulation 2026](https://link.springer.com/article/10.1007/s12273-026-1408-1)
- Seasonal residential AC flexibility depends significantly on appliance power, envelope and infiltration; real-world heating/cooling performance is insufficiently understood — [Energy and Buildings 2025](https://www.sciencedirect.com/science/article/abs/pii/S037877882501494X)
- Ventilation/latent load contributed 56–66.4% of building demand flexibility in one study, constrained by indoor air quality — [NSF PAR 10543353](https://par.nsf.gov/servlets/purl/10543353)
- A microgrid study (snippet) found price peaks and moderate temperatures give the best DR performance. Source attribution is unclear (one of the search-result PDFs); UNVERIFIED — [search result list, e.g. scitepress 2018](https://www.scitepress.org/PublishedPapers/2018/68010/68010.pdf)
- Heat-pump fleet flexibility (more than 300 units) can be estimated from meter data plus outdoor air temperature — [arXiv 1806.07670](https://arxiv.org/pdf/1806.07670)
- Roberts et al. estimate the temperature-sensitive share of hourly demand from fine-scale weather data across 31 US regions. This is a statistical temperature–load link similar in spirit to Pardo et al. 2002 — [arXiv 2109.00643](https://arxiv.org/abs/2109.00643)

### Inferences
- For a microgrid MILP, a tractable way to model flexibility as a function of ambient temperature is a temperature-indexed DR cap: DRcap_t = f(T_t), with f increasing above a cooling balance point and saturating at AC capacity. Pair it with a rebound/payback constraint. This sits between Gasca's empirical CDFs and Hao's virtual battery.
- Whether DR flexibility rises or falls with temperature is not monotone across the literature. More cooling load means more to curtail, but comfort and capacity limits at extreme heat cut it back. A GSA could test the direction of this effect.

### Gaps
- Gasca et al. 2021 PowerTech (doi 10.1109/PowerTech46648.2021.9495004): the DOI resolves to IEEE Xplore 9495004, but the abstract could not be read. Its exact title, its functional form for flexibility vs temperature, and its microgrid set-up are UNVERIFIED.
- I found no paper giving an explicit, reusable functional form for DR cap vs ambient temperature for tropical/Indian AC stock.
- Fatigue (declining participation across repeated events or consecutive hot days) was not found in any microgrid paper in this sweep.

---

## Q4. How does renewable penetration / curtailment change DR value (solar-hour shifting, duck curve)?

### Takeaway
At system level, DR value rises with VRE penetration because DR absorbs surplus and avoids curtailment. It then plateaus as DR and other flexibility (storage, transmission) saturate. Microgrid-level studies that sweep PV/wind size against DR value were not found.

### Cited Findings
- DR and storage become increasingly important and cost-effective at very high wind and solar penetration; inflexible grids force curtailment — [NREL Greening the Grid](https://docs.nrel.gov/docs/fy15osti/63041.pdf); [GtG web](https://greeningthegrid.org/integration-in-depth/demand-response-and-storage)
- Marginal value of incremental DR plateaus with rising DR penetration — [Energy 2020](https://www.sciencedirect.com/science/article/abs/pii/S0360544220303121)
- Flexible demand and storage raise prices when VRE is abundant and lower them when scarce, which stabilises VRE market value; the value plateaus once storage and transmission are available — [arXiv 2002.05209](https://arxiv.org/pdf/2002.05209)
- Demand flexibility limits curtailment (IEA brief) — [IEA, The Value of Demand Flexibility](https://iea.blob.core.windows.net/assets/4f11d63f-ebb0-44a4-9a53-ed98f264dc38/TheValueofDemandFlexibility.pdf)
- A planning study reports that DR flexibility can replace part of storage flexibility and avoid storage investment — [ResearchGate 350716710](https://www.researchgate.net/publication/350716710_Power_system_planning_with_high_renewable_energy_penetration_considering_demand_response)

### Inferences
- This is the most direct explanation of the team's zero Sobol indices for solar and wind. If renewables never exceed load, there is no surplus for DR to absorb and no midday-valley shifting channel. DR value then depends only on the peak/price structure. A MILP with surplus hours (or export limits) should switch this channel on.

### Gaps
- I found no microgrid-scale paper sweeping PV penetration against DR value with storage held at several sizes. India-specific duck-curve DR studies were not searched in depth.

---

## Q5. Papers studying DR value across many days/seasons/weather scenarios

### Takeaway
Year-long (8760 h) simulations exist for microgrids with batteries, and some DR papers use a few weather-day scenarios (sunny/cloudy/rainy) or seven operating scenarios. Studies reporting the distribution of DR value across days or seasons, as opposed to a single annual total or one representative day, are rare.

### Cited Findings
- A microgrid scheduling study compares sunny, cloudy and rainy conditions with storage and DR — [Scientific Reports 2026](https://www.nature.com/articles/s41598-026-44838-1)
- A DR MILP for microgrids reports savings of 13.1–38.0% across seven operating scenarios. That spread shows strong scenario dependence of DR value — [arXiv 2502.08764](https://arxiv.org/pdf/2502.08764)
- A rule-based hybrid microgrid study uses a full year of hourly solar, temperature and wind data with an 8760-h simulation — [PMC12800237](https://pmc.ncbi.nlm.nih.gov/articles/PMC12800237)
- Many microgrid models lack high-resolution 8760-h grid interaction (argument made in a 2026 battery–supercapacitor paper) — [ScienceDirect S2949821X26000426](https://www.sciencedirect.com/science/article/pii/S2949821X26000426)
- In a data-centre microgrid, cooling drives most of the seasonal swing, attributed to ambient temperature, non-linear cooling efficiency and thermal inertia — [arXiv 2609.19342](https://arxiv.org/pdf/2609.19342)
- A degradation-aware EMS evaluates annual costs — [Scientific Reports 2025](https://www.nature.com/articles/s41598-025-28469-6)
- A seasonal residential AC flexibility study — [Energy and Buildings 2025](https://www.sciencedirect.com/science/article/abs/pii/S037877882501494X)
- Roberts et al. use multi-region hourly weather — [arXiv 2109.00643](https://arxiv.org/abs/2109.00643)

### Gaps
- I found no paper that combines battery dispatch, temperature-dependent thermal loads, explicit rebound and a full-year (8760 h) analysis in one microgrid model, and then reports DR value per day or season.

---

## Q6. DR value as a joint function of weather + storage + price, especially via sensitivity analysis

### Takeaway
Not found. GSA (Sobol/Morris) has been applied to microgrid/REC EMS performance, to LCOS and to integrated-energy DR equipment efficiencies. No paper found here uses DR value as the GSA output with weather, storage and price inputs.

### Cited Findings
- A variance-based GSA of a renewable energy community EMS with BESS focused on forecast-input uncertainty — [ResearchGate 367143948](https://www.researchgate.net/publication/367143948_Development_of_an_Energy_Management_System_for_a_Renewable_Energy_Community_and_Performance_Analysis_via_Global_Sensitivity_Analysis)
- Morris + Sobol GSA of LCOS for PV-powered cooling: battery lifetime is the dominant parameter — [ResearchGate 348899105](https://www.researchgate.net/publication/348899105_Global_sensitivity_and_uncertainty_analysis_of_the_levelised_cost_of_storage_LCOS_for_solar-PV-powered_cooling)
- In a PV-battery robust design, the electricity-demand Sobol index is about 0.38 — [ResearchGate 349360800](https://www.researchgate.net/publication/349360800_Robust_design_optimization_of_a_renewable-powered_demand_with_energy_storage_using_imprecise_probabilities)
- Sobol GSA of integrated-energy device efficiency parameters vs cost, user satisfaction and related metrics in a DR-response-value context (Chinese) — [J. SJTU](https://xuebao.sjtu.edu.cn/CN/10.16183/j.cnki.jsjtu.2023.590)
- An industrial microgrid DR paper with PV uncertainty and battery operational cost reports a sensitivity analysis on real-time prices (type unclear) — [ResearchGate 352535016](https://www.researchgate.net/publication/352535016_Demand_Response_for_Industrial_Micro-Grid_Considering_Photovoltaic_Power_Uncertainty_and_Battery_Operational_Cost)

### Inferences
- The team's proposed question ("which input conditions/directions drive DR value") with Sobol indices, including second-order DR × battery and DR × temperature terms, appears to be an unoccupied niche. It is especially so with degradation cost and temperature-dependent flexibility switched on.

---

## Q7. Overall Gaps (combinations searched for and not found), searches tried, confidence

### Takeaway
The main gap is a microgrid study that quantifies interaction effects: DR value as a joint function of battery size, degradation cost, ambient temperature and price, via GSA or a factorial design, over many days. India/tropical contexts and DR fatigue are also nearly absent.

### Cited Findings
- Closest Indian items are an Odisha cyclone microgrid with load-shifting DR and battery-life-aware operation — [SCS 2025](https://www.sciencedirect.com/science/article/abs/pii/S2210670725001672) — and an Indian residential distribution system with AC/water-heater DR (about 25% peak cut) — [ECM:X 2025](https://www.sciencedirect.com/science/article/pii/S259017452500087X). Neither models temperature-dependent AC flexibility with a battery.

### Gaps (combinations not found)
1. Formal DR × battery interaction (cross-partial or second-order Sobol) in microgrid cost or peak shaving: NOT FOUND.
2. DR value with vs without battery degradation cost, or DR value against a swept degradation coefficient: NOT FOUND.
3. Temperature-dependent DR cap + battery + degradation in one day-ahead MILP: NOT FOUND. Pieces exist (#1, #2/#3, #26, #30).
4. GSA with DR value as output and weather + storage + price as inputs: NOT FOUND.
5. Distribution of DR value across many days or seasons (as opposed to an annual total or a representative day) in a microgrid with storage: NOT FOUND. Only scenario sets of 3–7 cases (#28, #31).
6. DR fatigue (participation decay over consecutive events or heatwave days) in microgrid dispatch: NOT FOUND.
7. Rebound modelled jointly with a battery that can cover the rebound peak: NOT FOUND explicitly. Rebound appears in building-level studies (#14) and thesis-level aggregator work.
8. India/tropical microgrid with temperature-dependent AC DR + battery: NOT FOUND.
9. Microgrid PV/wind sweep against DR value at several battery sizes (does surplus switch on complementarity?): NOT FOUND.

### Searches tried (WebSearch unless noted)
- "demand response battery storage complementary substitute microgrid co-optimized sizing"
- "microgrid battery degradation cost demand response energy management Zia 2019 Applied Energy"
- "thermostatically controlled loads flexibility as function of ambient temperature aggregate"
- "air conditioning demand response heatwave performance hot climate flexibility temperature dependent"
- "value of demand response increases with renewable penetration curtailment storage competition flexibility"
- "global sensitivity analysis Sobol demand response microgrid battery cost savings uncertainty"
- "Gasca 2021 PowerTech temperature-dependent demand response flexibility"
- "India microgrid demand response air conditioning battery storage tropical climate optimisation"
- "\"Ambient Temperature Impact on the Aggregated Demand Response Flexibility in Microgrids\""
- "demand response energy storage substitutes or complements marginal value interaction study"
- "microgrid demand response year-round seasonal analysis 8760 hours battery temperature-dependent load rebound"
- "Energy 2020 \"Demand response for variable renewable energy integration…\" authors"
- "battery degradation reduces value of demand response … with and without degradation"
- WebFetch attempts: IEEE Xplore 9495004 (empty page); Nature s41598-026-35145-w (auth redirect); ScienceDirect S0360544220303121 and S2352152X25016184 (403); DOE-EE-1282 PDF (binary, not parsed); arXiv 2109.00643 (succeeded).
- Not searched (suggested follow-ups): forward citations of Zia 2019 and Hao 2015; "DR fatigue" / "participation decay" microgrid; "rebound" + "battery covers rebound"; IEEE TSG/TSTE keyword searches for "complementarity" of DR and ESS; LBNL "India cooling demand flexibility"; Scopus query (DR AND "energy storage" AND (Sobol OR "global sensitivity")).

### Confidence
- Medium for the gap claims. About 13 searches plus 6 fetches were run, and many top venues (IEEE TSG/TPWRS/TSTE, Applied Energy) were reached only through snippets. A Scopus/Web of Science Boolean query should be run to confirm gaps 1, 2 and 4 before the paper states them as absences.
- High that temperature-dependent TCL flexibility is an established modelling area (#2, #4, #5, #6).
- Low for snippet-only numbers (36.6%, 29.7%, ~9%, 60%/85%, 5–40%, 45.2%, 25%, 3%, 14.22%) and for the unverified bibliographic fields.
