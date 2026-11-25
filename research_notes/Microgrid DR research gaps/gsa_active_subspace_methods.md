# Global Sensitivity Analysis, UQ and Active Subspaces in Demand Response and Microgrid Studies (2015–2026)

Scope note: this was a web-search-based sweep run on 2026-11-19, using about 40 searches and fetches. Where I relied on search-engine abstracts or landing pages rather than the paper text, I mark the entry **[unverified]**. I list no DOI unless it appeared in a source page or URL. Where a DOI is recalled from memory and was not seen in this session, it is marked as such.

Flag legend used in the master table: GSA = variance/global SA used; AS = active subspace used; DRP = DR *program-design* parameters (incentive, trigger threshold, duration cap, participation cap, enrolment) varied as SA inputs; Reb = rebound/payback modelled; Fat = fatigue modelled; Temp = temperature-dependent flexibility; Bat = battery included; IN = India context. Y / N / ? (? = could not determine from accessible text).

## Q1. Which papers apply Sobol / Morris / FAST / PAWN / Shapley / PCE-based GSA to DR, flexible loads, DSM, or microgrid dispatch and sizing? What did they vary, and what output did they analyse?

### Takeaway
Variance-based GSA is well established for **distributed-energy-system (DES) design**, **microgrid and distribution power flow**, and **building thermal and flexibility physics**. It is almost absent for **DR program economics**. The only paper found that pairs Sobol GSA with an explicit DR-bearing dispatch model is Huang et al. (2025, J. Shanghai Jiao Tong Univ.). Its Sobol inputs are *device efficiencies*, not DR program or behavioural parameters. No paper found uses FAST/eFAST or PAWN on a DR or microgrid economic model.

### Cited Findings

**A. GSA where DR is in the model (closest prior art)**
- Huang Yixiang, Dou Xun, Li Linxi, Yang Hanyu, Yu Jiancheng, Huo Xianxu, "Quantitative Method of Response Value of Integrated Energy Equipment Based on Global Sensitivity Analysis," *J. Shanghai Jiao Tong Univ.* 59(5):569–579, 2025 (online first Feb 2024), DOI 10.16183/j.cnki.jsjtu.2023.590.
  - The model is an IES operating-cost minimisation with multiple types of integrated DR. The authors fit a PSO-BP neural-network surrogate and apply Sobol GSA to it.
  - **Inputs varied:** device efficiencies η_AC [3,4], η_LBR, η_GB, η_HRB, η_ESS, η_HS (ranges in Table 1).
  - **Outputs:** operating cost, user satisfaction, integrated energy utilisation rate, electricity-substitution rate.
  - DR limits (max shiftable/curtailable %) are listed in Table 2 but **not shown as GSA inputs**. Incentives, elasticity, rebound and fatigue are not mentioned.
  - The model includes electrical storage (0.2–2 MWh). The case is a Jiangsu commercial park. — [SJTU EN page](https://xuebao.sjtu.edu.cn/EN/10.16183/j.cnki.jsjtu.2023.590); [CN page](https://xuebao.sjtu.edu.cn/CN/10.16183/j.cnki.jsjtu.2023.590)

**B. GSA for DES / microgrid design and operation (no DR program parameters)**
- Mavromatidis G., Orehounig K., Carmeliet J., "Uncertainty and global sensitivity analysis for the optimal design of distributed energy systems," *Applied Energy* 214:219–238, 2018.
  - Method: Monte Carlo uncertainty analysis plus **Morris screening followed by Sobol**.
  - Finding: energy demand patterns and energy-carrier prices drive most of the variability in optimal cost. Investment costs and technical parameters have minimal influence.
  - Swiss neighbourhood case. Many MC-optimal designs deviate significantly from the deterministic design. — [RePEc](https://econpapers.repec.org/RePEc:eee:appene:v:214:y:2018:i:c:p:219-238); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0306261918300710). DOI 10.1016/j.apenergy.2018.01.062 is inferred from the [Scribd file name](https://www.scribd.com/document/505341974/j-apenergy-2018-01-062) **[unverified]**.
- Wei Shangshang, Li Yiguo, Gao Xianhua, Lee Kwang Y., Sun Li, "Multi-stage Sensitivity Analysis of Distributed Energy Systems: A Variance-based Sobol Method," *J. Modern Power Systems and Clean Energy*, 2020, DOI 10.35833/MPCE.2020.000134.
  - Method: Sobol individual, interaction and total indices across three stages (evaluation criteria, optimal design, economic operation).
  - Finding: only a few parameters matter, and **interactions matter far more in the design stage** than in the operation stage. Exact inputs: **[unverified]**. — [oa.mg record](https://oa.mg/work/10.35833/mpce.2020.000134); [IEEE Xplore 9195104](https://ieeexplore.ieee.org/document/9195104)
- "Global sensitivity analysis for design and operation of distributed energy systems: A two-stage approach," *Sustainable Energy Technologies and Assessments*, 2023. Authors are probably De Mel I., Klymenko O.V., Short M. **[unverified]**, based on the linked [AIChE 2019 abstract](https://www.aiche.org/conferences/aiche-annual-meeting/2019/proceeding/paper/373ah-methodology-global-sensitivity-analysis-operation-distributed-energy-systems-using-two-stage). Sobol on a two-stage design/operation DES model. Inputs and outputs: **[unverified]**, paywalled (403). — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S2213138823000565); [ResearchGate](https://www.researchgate.net/publication/367531976_Global_sensitivity_analysis_for_design_and_operation_of_distributed_energy_systems_A_two-stage_approach)
- "Multi-objective optimization of hybrid energy storage systems under uncertainty," *J. Energy Storage*, 2024 **[authors unverified]**. PCE-derived Sobol indices. LCOE is highly sensitive to electricity price (up to 85%) in cost-optimal designs; PV and H2-storage costs dominate in emission-optimal designs. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S2352152X24048047)
- "Robust design optimization of a renewable-powered demand with energy storage using imprecise probabilities," c. 2021 **[authors/venue unverified]**. Sobol on LCOE; future electricity-price uncertainty dominates. — [ResearchGate](https://www.researchgate.net/publication/349360800_Robust_design_optimization_of_a_renewable-powered_demand_with_energy_storage_using_imprecise_probabilities)
- "Identification of typical district configurations: A two-step global sensitivity analysis framework," *Energy*, 2024 **[details unverified]**. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0360544224008880)
- "Morris-Based Optimization of Battery Energy Storage System Control Parameters Under High Wind Energy Penetration," *Energies* 19(3):827, 2026, DOI 10.3390/en19030827. Morris screening of BESS controller parameters to cut the search dimension before IGA/GWO tuning. — [MDPI DOI](https://doi.org/10.3390/en19030827)

**C. GSA for microgrid and distribution power flow (technical outputs, not DR value)**
- "Global Sensitivity Analysis of Islanded Microgrid Power Flow," IEEE Xplore doc 8586617, c. 2018 **[authors/year unverified]**. Sobol by Monte Carlo with Levenberg–Marquardt power flow. Inputs: renewable and load uncertainty. 33-bus islanded MG. — [IEEE Xplore](https://ieeexplore.ieee.org/document/8586617/)
- Wang Han, Yan Zheng, Xu Xiaoyuan, He Kun, "Evaluating Influence of Variable Renewable Energy Generation on Islanded Microgrid Power Flow," *IEEE Access*, 2018 (Xplore doc 8533339; DOI not verified).
  - Method: **Shapley-value GSA index for correlated inputs**, with **sparse PCE** surrogates.
  - Inputs: renewable generation, loads, and their correlations. Output: power flow. Test systems: 33- and 69-bus. — [author page](https://wanghan126.github.io/publication/2018-11-13-journal-en-Evaluating%20Influence%20of%20Variable%20Renewable%20Energy%20Generation%20on%20Islanded%20Microgrid%20Power%20Flow)
- Ye Ketian, Zhao Junbo, Huang Can, Duan Nan, Zhang Yingchen, Field Thomas E., "A Data-Driven Global Sensitivity Analysis Framework for Three-Phase Distribution System with PVs," *IEEE Trans. Power Systems*, 2021 (LLNL-JRNL-823259; DOI not verified).
  - Method: GP and ANOVA-kernel surrogates, with Sobol indices by sampling or analytical ANOVA.
  - Inputs: load and PV P/Q injections. Output: voltage. Test systems: IEEE 37/123-bus and a real 240-bus feeder.
  - The paper frames local sensitivity as the norm in distribution systems. — [OSTI PDF](https://www.osti.gov/pages/servlets/purl/1787216) (text extracted in this session)
- LLNL-CONF-815371, "Data-driven Global Sensitivity Analysis of …" **[title/venue truncated; unverified]**.
  - Says local SA is widely used in distribution systems while global methods have received little attention.
  - Says PCE-based GSA needs accurate physical models, which are hard to build **when flexible loads and DR are involved**. Search snippet only. — [OSTI](https://www.osti.gov/servlets/purl/1811215)
- Wang Xiaoting, Liu Rong-Peng, Wang Xiaozhe, Bouffard François, "A Comparative Study of Polynomial Chaos Expansion-Based Methods for Global Sensitivity Analysis in Power System Uncertainty Control," arXiv 2307.07080 (2023), accepted to *IEEE TCAS-II*. ANCOVA-based GSA with correlated inputs. Does not mention DR. — [arXiv](https://arxiv.org/abs/2307.07080)
- Carta J.A., Díaz S., Castañeda A., "A global sensitivity analysis method applied to wind farm power output estimation models," *Applied Energy* 280:115968, 2020, DOI 10.1016/j.apenergy.2020.115968.
  - Method: **Shapley effects with R-vine copulas**, 22 inputs.
  - Finding: wind speed, power set-point and turbulence intensity account for about 98.6% of variance. — [IDEAS/RePEc](https://ideas.repec.org/a/eee/appene/v280y2020ics0306261920314203.html); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0306261920314203)
- "Impedance modeling, parameters sensitivity and stability analysis of hybrid DC ship microgrid," *Electric Power Systems Research*, 2023 **[authors unverified]**. Variance-based Sobol on stability parameters. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0378779623007897)

**D. GSA for building / community flexibility (physics side of DR)**
- Lv G., Duarte Roa C., Zhao K., Ge J., "Energy Flexibility and Sensitivity Analysis of High Thermal Mass Radiant Terminals," *ASHRAE Winter Conference Proceedings*, 2025 **[DOI not found]**.
  - Method: Sobol on load-shifting flexibility.
  - Inputs: window-wall ratio, orientation, room dimensions, internal gains, thermal-mass parameters. — [ResearchGate](https://www.researchgate.net/publication/386461240_Energy_Flexibility_and_Sensitivity_Analysis_of_High_Thermal_Mass_Radiant_Terminals); [eScholarship](https://escholarship.org/uc/item/3c2958x1)
- Johra H., Marszal-Pomianowska A., Ellingsgaard J.R., Liu M., "Building energy flexibility: a sensitivity analysis and key performance indicator comparison," *J. Phys.: Conf. Ser.* 1343:012064, 2019 (CISBAT 2019). ANOVA-based sensitivity over six case studies. Insulation level is the most influential factor on most flexibility KPIs, and thermal mass matters in poorly insulated buildings. — [AAU VBN](https://vbn.aau.dk/en/publications/building-energy-flexibility-a-sensitivity-analysis-and-key-perfor); [thesis PDF](https://projekter.aau.dk/projekter/files/294585279/Master_Thesis_John.pdf)
- "A Toolbox for Design of Experiments for Energy Systems in Co-Simulation and Hardware Tests," arXiv 2410.16923 (2024) **[authors unverified]**.
  - Method: Sobol S1/ST from 1024 samples on a local energy community with a heat pump.
  - Finding: PV scaling has the largest first-order effect on self-consumption, followed by heat-pump power. — [arXiv](https://arxiv.org/pdf/2410.16923)
- "Uncertainty quantification in load profiles with rising EV and PV adoption: the case of residential, industrial, and office buildings," arXiv 2512.01914 (2025) **[authors unverified]**.
  - Method: variance-based SA.
  - Finding: residential and industrial load profiles are sensitive almost only to PV. The office is more sensitive to EV, and EV drives mean ramp. — [arXiv](https://arxiv.org/pdf/2512.01914)
- "Sensitivity analysis of cooling demand applied to a large office building," *Energy and Buildings*, 2021 **[authors unverified]**. Morris and Sobol. Ventilation rate gives 50–70% of total-effect variance for annual and **peak** HVAC demand, and peak demand is more sensitive than annual. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0378778820334897)
- "Global sensitivity analysis for Building-Stock Energy Models: Application of three global approaches" **[venue/authors unverified]**. Compares Sobol, Morris and DMIM. Sobol and DMIM explain 95% of variation with four inputs; Morris gives broader ranges. — [ResearchGate](https://www.researchgate.net/publication/365926571_Global_sensitivity_analysis_for_Building-Stock_Energy_Models_Application_of_three_global_approaches)
- "Global sensitivity analysis for large scale building energy …," IBPSA Building Simulation 2021. Sobol convergence at 20, 100 and 1000 buildings. — [IBPSA PDF](https://publications.ibpsa.org/proceedings/bs/2021/papers/bs2021_31113.pdf)
- "Global Sensitivity Analysis for Integrated Heat and Electricity Energy System" (c. 2024) **[details unverified]**. — [ResearchGate](https://www.researchgate.net/publication/385776290_Global_Sensitivity_Analysis_for_Integrated_Heat_and_Electricity_Energy_System)

**E. UQ (Monte Carlo, non-GSA) of DR potential, for contrast**
- "Quantifying demand flexibility of building energy systems under uncertainty" (c. 2022) **[authors/venue unverified]**. Monte Carlo stochastic simulation of two DR strategies, then a data-driven estimator with R² > 0.9. Not a variance decomposition. — [ResearchGate](https://www.researchgate.net/publication/358194761_Quantifying_demand_flexibility_of_building_energy_systems_under_uncertainty)
- Chen et al., "Demand response potential evaluation for residential air conditioning loads," *IET Gener. Transm. Distrib.*, 2018. AC DR potential depends on outdoor temperature, comfort settings and building thermal properties, and uncertainty in these complicates assessment. Its SA method is **[unverified]**. — [Wiley](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/iet-gtd.2018.5299)

**F. DR-in-microgrid studies that vary DR parameters only by OAT sweeps (evidence for the gap)**
- "Stochastic Optimization of Microgrid Participating Day-Ahead Market Operation Strategy with Consideration of Energy Storage System and Demand Response," *Energies* 13(5):1255, 2020, DOI 10.3390/en13051255. OAT sweeps of DR cost and DR adjustable ratio. DR lowers operating cost by 4.17%. Includes battery. — [MDPI DOI](https://doi.org/10.3390/en13051255)
- "An optimized demand response framework for enhancing power system reliability under wind power and EV-induced uncertainty," 2025 (PMC12219640) **[authors unverified]**. Participation rate treated as a sensitivity parameter, by OAT per the search summary. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12219640/)
- "An intelligent incentive-based demand response program for exhaustive environment constrained techno-economic analysis of microgrid system," *Sci. Rep.* 2025. Participation fixed at 30–40% scenarios; about 8% peak reduction at 40% **[figures from search summary; unverified]**. — [Nature](https://www.nature.com/articles/s41598-025-85175-z)
- "Assessing capacity credit of demand response in smart distribution grids with behavior-driven modeling framework," *IJEPES* **[year unverified]**. Participation treated as a Z-number uncertainty. Not GSA. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0142061519323609)
- "Optimal planning and sizing of microgrid cluster for performance enhancement," *Sci. Rep.* 2024. Explicit OAT over GHI, PV price, battery price and allowed battery usage. — [Nature](https://www.nature.com/articles/s41598-024-75906-z)
- "Cost-Effective Design of Grid-tied Community Microgrid," arXiv 2503.07414. OAT: a 20% higher purchase price raises LCOE by about 10%. — [arXiv](https://arxiv.org/pdf/2503.07414)
- "Techno-economic optimization of a hybrid renewable microgrid for EV charging: Egypt and Türkiye," 2026. OAT: discount and inflation rates have ±18–23% impact on LCOE **[text partly garbled; unverified]**. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2590123026009758)

### Master inventory table

| # | Paper (short) | Year | Venue | DOI / URL | Method | Inputs varied | Output | GSA | AS | DRP | Reb | Fat | Temp | Bat | IN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Huang et al., IES response value | 2025 | J. SJTU 59(5) | 10.16183/j.cnki.jsjtu.2023.590 | Sobol on PSO-BP surrogate | device efficiencies | cost, satisfaction, utilisation, substitution | Y | N | N | N | N | ? | Y | N |
| 2 | Mavromatidis et al., DES design | 2018 | Applied Energy 214 | [RePEc](https://econpapers.repec.org/RePEc:eee:appene:v:214:y:2018:i:c:p:219-238) (DOI 10.1016/j.apenergy.2018.01.062 unverified) | MC + Morris + Sobol | demand, carrier prices, invest. costs, tech params | optimal cost/design | Y | N | N | N | N | ? | ? | N |
| 3 | Wei et al., multi-stage DES Sobol | 2020 | JMPSCE | 10.35833/MPCE.2020.000134 | Sobol (S1, interactions, ST) | DES params [unverified] | criteria/design/operation metrics | Y | N | N | ? | ? | ? | ? | N |
| 4 | Two-stage GSA DES (De Mel et al.?) | 2023 | SETA | [SD](https://www.sciencedirect.com/science/article/abs/pii/S2213138823000565) | Sobol [unverified] | ? | design + operation cost | Y | N | ? | ? | ? | ? | ? | N |
| 5 | Hybrid storage MOO under uncertainty | 2024 | J. Energy Storage | [SD](https://www.sciencedirect.com/science/article/abs/pii/S2352152X24048047) | PCE-Sobol | prices, tech costs | LCOE, emissions | Y | N | N | N | N | N | Y | N |
| 6 | Robust design w/ imprecise probabilities | ~2021 | ? | [RG](https://www.researchgate.net/publication/349360800) | Sobol | price, costs | LCOE | Y | N | N | N | N | N | Y | N |
| 7 | Morris BESS control params | 2026 | Energies 19(3):827 | 10.3390/en19030827 | Morris screening | BESS controller params | control performance | Y | N | N | N | N | N | Y | N |
| 8 | GSA islanded MG power flow | ~2018 | IEEE (doc 8586617) | [Xplore](https://ieeexplore.ieee.org/document/8586617/) | Sobol MC | RES, load | power flow | Y | N | N | N | N | N | ? | N |
| 9 | Wang, Yan, Xu, He | 2018 | IEEE Access | [author page](https://wanghan126.github.io/publication/2018-11-13-journal-en-Evaluating%20Influence%20of%20Variable%20Renewable%20Energy%20Generation%20on%20Islanded%20Microgrid%20Power%20Flow) | Shapley GSA + sparse PCE | RES, load, correlations | power flow | Y | N | N | N | N | N | ? | N |
| 10 | Ye, Zhao et al., data-driven GSA | 2021 | IEEE TPWRS | [OSTI](https://www.osti.gov/pages/servlets/purl/1787216) | GP/ANOVA-kernel Sobol | PV, load injections | voltage | Y | N | N | N | N | N | N | N |
| 11 | Wang, Liu, Wang, Bouffard, PCE GSA | 2023 | arXiv / IEEE TCAS-II | [arXiv 2307.07080](https://arxiv.org/abs/2307.07080) | PCE-ANCOVA | correlated uncertainties | security metrics | Y | N | N | N | N | N | N | N |
| 12 | Carta, Díaz, Castañeda | 2020 | Applied Energy 280 | 10.1016/j.apenergy.2020.115968 | Shapley + vine copula | 22 wind farm inputs | power output | Y | N | N | N | N | N | N | N |
| 13 | DC ship microgrid stability | 2023 | EPSR | [SD](https://www.sciencedirect.com/science/article/abs/pii/S0378779623007897) | Sobol | impedance/control params | stability | Y | N | N | N | N | N | ? | N |
| 14 | Ma, Cui, Wang, Zhao, CMLD AS | 2021 | IEEE TPWRS 36(6) | 10.1109/TPWRS.2021.3078671 | Active subspace | WECC CMLD parameters | dynamic response fit | N* | Y | N | N | N | N | N | N |
| 15 | Lv et al., radiant terminals | 2025 | ASHRAE Winter Conf. | [eScholarship](https://escholarship.org/uc/item/3c2958x1) | Sobol | geometry, gains, thermal mass | load-shift flexibility | Y | N | N | ? | N | Y | N | N |
| 16 | Johra et al., flexibility SA/KPI | 2019 | J. Phys. Conf. Ser. 1343 | [VBN](https://vbn.aau.dk/en/publications/building-energy-flexibility-a-sensitivity-analysis-and-key-perfor) | ANOVA tests | insulation, thermal mass, etc. | flexibility KPIs | partial | N | N | ? | N | Y | N | N |
| 17 | DoE toolbox co-simulation | 2024 | arXiv 2410.16923 | [arXiv](https://arxiv.org/pdf/2410.16923) | Sobol S1/ST | PV scale, HP power, heat profile | self-consumption, supply temp | Y | N | N | N | N | ? | ? | N |
| 18 | UQ load profiles EV/PV | 2025 | arXiv 2512.01914 | [arXiv](https://arxiv.org/pdf/2512.01914) | variance-based | PV, EV adoption | load profile stats, ramps | Y | N | N | N | N | N | ? | N |
| 19 | Office cooling Morris+Sobol | 2021 | Energy & Buildings | [SD](https://www.sciencedirect.com/science/article/abs/pii/S0378778820334897) | Morris + Sobol | 8 building inputs | annual and peak HVAC demand | Y | N | N | N | N | Y | N | N |
| 20 | Flexibility under uncertainty (MC) | ~2022 | ? | [RG](https://www.researchgate.net/publication/358194761) | MC + data-driven | building/DR uncertainties | DR flexibility indices | N | N | ? | ? | N | ? | ? | N |
| 21 | Energies 13:1255 MG + DR | 2020 | Energies | 10.3390/en13051255 | stochastic opt + OAT | DR cost, adjustable ratio | operating cost | N | N | partial (OAT) | ? | N | N | Y | N |
| 22 | MG cluster sizing | 2024 | Sci. Rep. | [Nature](https://www.nature.com/articles/s41598-024-75906-z) | OAT | GHI, PV/battery prices, battery use | cost | N | N | N | N | N | N | Y | ? |
| 23 | Usher, Barnes, Moksnes, Niet | 2023 | Open Res. Europe 3:30 | 10.12688/openreseurope.15461.1 | Morris (OSeMOSYS) | all ESOM params | cost, capacities | Y | N | N | N | N | N | ? | N |
| 24 | Yliruka, Moret, Shah | 2023 | Comput. Chem. Eng. 177 | 10.1016/j.compchemeng.2023.108287 | GSA incl. modelling choices | params + spatial resolution | cost, network capacities | Y | N | N | N | N | N | ? | N |
| 25 | Rural India mini-grid sizing | ~2022 | ? | [RG](https://www.researchgate.net/publication/365273802) | 6-parameter cost sensitivity (method ?) | demand growth etc. | cost | ? | N | N | N | N | N | Y? | Y |

\*Ma et al. use active-subspace eigenvectors as sensitivity metrics but do not compute Sobol indices **[from abstract]**.

### Inferences
- The literature splits into three groups: (i) GSA of **design and cost** in DES and microgrids, where DR is absent or fixed; (ii) GSA of **technical power-flow or stability** outputs; and (iii) GSA of **building-physics flexibility**. None of the three uses DR *value* (cost saving or peak reduction from a DR program) as the output together with program-design inputs.
- Huang et al. (2025) is the strongest "nearest neighbour" and must be cited and distinguished. It ranks *equipment*, not *program levers or behaviour*, and it uses a neural-network surrogate rather than a transparent rule-based simulator.
- Across DES studies, prices and demand dominate cost variance (Mavromatidis 2018; the J. Energy Storage 2024 paper). This gives the team a prior to test: does price or load dominate DR value as well, or do behavioural and program parameters?

### Gaps
- Paywalls (ScienceDirect 403, IEEE Xplore empty) prevented verifying inputs and outputs for Wei et al. 2020, the SETA 2023 two-stage paper, and the J. Energy Storage 2024 paper.
- CNKI and Wanfang (Chinese databases) were not searched directly. Chinese-language DR + Sobol papers may exist beyond Huang et al.
- No FAST, eFAST, RBD-FAST or PAWN application to DR or microgrid economics was found. The only FAST hit was a building-simulation method paper (EASI RBD-FAST, [ResearchGate](https://www.researchgate.net/publication/353993680_EASI_RBD-FAST_An_efficient_method_of_global_sensitivity_analysis_for_present_and_future_challenges_in_building_performance_simulation)).

## Q2. Has anyone applied active subspaces, active manifolds or gradient-based dimension reduction to DR, flexibility or microgrid economics?

### Takeaway
No. Active subspaces appear in power and energy only for **component or physical models**: the WECC composite load model (Ma et al. 2021, verified), Li-ion battery models, single-diode PV cells, and wind-plant wake models. No application to DR, demand flexibility, microgrid dispatch economics or DR program design was found.

### Cited Findings
- Ma Z., Cui B., Wang Z., Zhao D., "Parameter Reduction of Composite Load Model Using Active Subspace Method," *IEEE Trans. Power Systems* 36(6):5441–5452, 2021, DOI 10.1109/TPWRS.2021.3078671.
  - The authors write the WECC CMLD in discrete-time form and use the active subspace to find the most influential parameter directions, capturing both sensitivities and parameter interdependence.
  - Motivation: a lower-dimensional search space cuts model runs in parameter identification. **Verified** (NREL and NSF PAR records). — [NREL Research Hub](https://research-hub.nrel.gov/en/publications/parameter-reduction-of-composite-load-model-using-active-subspace/); [NSF PAR](https://par.nsf.gov/biblio/10326004-parameter-reduction-composite-load-model-using-active-subspace-method); [OSTI](https://www.osti.gov/biblio/1846806)
- Later load-model papers cite Ma et al. as *the* active-subspace precedent. One, a dynamic-load-model tailoring paper (~2025), uses information geometry and notes that active subspaces extend local SA over a nonlocal domain. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S2352467725003522); [Symmetry 17(4):481, 2025](https://www.mdpi.com/2073-8994/17/4/481)
- Constantine P.G., Doostan A., "Time-dependent global sensitivity analysis with active subspaces for a lithium ion battery model," arXiv 1606.08770. They find a **one-dimensional active subspace in a 19-parameter** battery model, and the eigenvector-based metrics agree with an earlier Sobol study. Journal venue **[unverified]**. — [arXiv](https://arxiv.org/pdf/1606.08770)
- Constantine P.G., Zaharatos B., Campanelli M., "Discovering an active subspace in a single-diode solar cell model," arXiv 1406.7607 (2014; journal version c. 2015 **[unverified]**). A dominant 1-D active subspace for maximum power, presented as an alternative to Sobol. — [arXiv](https://arxiv.org/pdf/1406.7607)
- Constantine P.G., Diaz P., "Global sensitivity metrics from active subspaces," arXiv 1510.04361 (journal version in *Reliability Eng. & System Safety* 2017, from memory **[unverified]**). Defines activity scores as GSA metrics. — [arXiv](https://arxiv.org/pdf/1510.04361)
- "Active Subspaces for Wind Plant Surrogate Modeling," NREL conference paper, 2018 **[authors unverified]**. A single active direction dominates the sensitivity of plant power to turbine axial-induction factors, and a quadratic ridge surrogate on that direction makes UQ tractable. — [OSTI 1433796](https://osti.gov/biblio/1433796-active-subspaces-wind-plant-surrogate-modeling)
- "Multi-Fidelity Active Subspaces for Wind Farm Uncertainty Quantification," NREL conference paper **[year/authors unverified]**. — [OSTI 1770896](https://www.osti.gov/biblio/1770896)
- Methodological: Constantine et al., "Exploiting Active Subspaces to Quantify Uncertainty in …" (scramjet; 7 parameters reduced to 1 active variable). — [arXiv 1408.6269](https://arxiv.org/pdf/1408.6269); AS + graph-accelerated PCE, [arXiv 2405.05556](https://arxiv.org/pdf/2405.05556)
- A search for "active subspace" with power flow, distribution network or UQ returned only wind, aerospace and DNN work. — [search results incl. OSTI 1770896, arXiv 2309.03061]

### Inferences
- The team's result ("one active direction explains ~80% of gradient energy") would be, as far as this search could find, the **first active-subspace analysis of DR economics or microgrid dispatch value**.
- The precedents (battery, PV, wind) all report a dominant 1-D subspace, so a 1-D active variable for DR value is consistent with how such models typically behave. The team should still report the eigenvalue gap and bootstrap intervals, as Constantine's methodology recommends **[recommendation, not a citation]**.
- Ma et al. 2021 is a *parameter-identification* use: it reduces load-model parameters. The team's use is *design and decision*: finding input directions to set DR program levers. The distinction is citable as novelty.

### Gaps
- I did not find whether Ma et al.'s companion paper on a "mathematical representation" of WECC with active subspaces was published. It was only listed as accepted in a [PSERC S-84G report](https://documents.pserc.wisc.edu/documents/publications/reports/2021_reports/S_84G_Final_Report.pdf) **[unverified]**.
- Active *manifolds* (Bridges et al.) and other gradient-based reductions (e.g., derivative-based GSM/DGSM, kernel dimension reduction) were not separately searched for in energy. No hits surfaced incidentally.

## Q3. Has anyone treated DR program-design parameters as GSA inputs, jointly with behavioural parameters and weather/storage parameters?

### Takeaway
Not found. DR program levers (incentive, participation rate, DR cost, adjustable ratio) appear only in **OAT sweeps** or as fixed scenarios. Behavioural parameters (elasticity, rebound, fatigue) appear in DR models but not as GSA inputs. The only Sobol + DR paper (Huang et al. 2025) varies device efficiencies only.

### Cited Findings
- Energies 2020 MG + ESS + DR: DR cost and adjustable ratio were swept one at a time. Cost falls as the adjustable ratio rises and rises with DR cost. — [MDPI](https://doi.org/10.3390/en13051255)
- Participation rate as an OAT sensitivity parameter in a wind/EV reliability DR framework. — [PMC12219640](https://pmc.ncbi.nlm.nih.gov/articles/PMC12219640/)
- Incentive-based microgrid DR with participation fixed at 30–40% scenarios. — [Sci. Rep. 2025](https://www.nature.com/articles/s41598-025-85175-z)
- Gamified DR for PV microgrids with "behavioural adaptation modelling" (NSGA-III) is an optimisation, not GSA **[details unverified]**. — [Sci. Rep. 2025](https://www.nature.com/articles/s41598-025-13904-5)
- Participation as a Z-number uncertainty in DR capacity credit is uncertainty propagation, not variance attribution. — [IJEPES](https://www.sciencedirect.com/science/article/abs/pii/S0142061519323609)
- Huang et al. 2025: DR max-shift and curtail percentages appear only in a parameter table and are not varied in Sobol. — [SJTU](https://xuebao.sjtu.edu.cn/EN/10.16183/j.cnki.jsjtu.2023.590)
- Elasticity itself is highly uncertain: correcting for aggregation, heterogeneity, price trends and endogeneity changes estimated residential price elasticity by 50–100%. This supports treating elasticity as a random GSA input. — [Energy Policy (ScienceDirect)](https://www.sciencedirect.com/science/article/abs/pii/S0301421516303937)
- Temperature dependence of AC DR potential (outdoor temperature, comfort settings, thermal properties) is recognised as an uncertainty driver, but it is assessed without GSA. — [IET GTD 2018](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/iet-gtd.2018.5299)

### Inferences
- A joint GSA input vector of {program levers: price threshold, max shed fraction, participation, incentive/kWh, max consecutive event hours} plus {behaviour: elasticity, rebound fraction} plus {exogenous: load, price, solar, wind, battery} appears **unpublished**.
- The specific levers "max consecutive event hours" and "rebound/payback fraction" did not appear as SA inputs in any hit.

### Gaps
- Fatigue (declining response over repeated events) as a modelled parameter in DR + GSA: no hits. It is not clear the term is even standardised in the DR-microgrid literature I found.
- IEEE Xplore and Scopus keyword searches with Boolean filters were not available. Coverage is limited to what general web search indexes.

## Q4. Which papers explicitly critique one-at-a-time (OAT) sensitivity analysis in energy-system or DR studies?

### Takeaway
Strong OAT critiques exist for **energy system optimisation models (ESOMs)** and for modelling in general (Saltelli). Distribution-system power-flow papers also note the dominance of local SA. No paper was found that critiques OAT specifically in **DR** studies, even though DR-microgrid papers routinely use OAT (Q1 F).

### Cited Findings
- Saltelli A. et al., "Why so many published sensitivity analyses are false: A systematic review of sensitivity analysis practices," *Environmental Modelling & Software* 114:29–39, 2019, DOI 10.1016/j.envsoft.2019.01.012. 42% of highly cited papers that use SA fail to explore the input space properly, and OAT explores only one-dimensional corridors. — [arXiv 1711.11359](https://arxiv.org/pdf/1711.11359.pdf); [BORA](https://bora.uib.no/bora-xmlui/handle/1956/21628)
- Popular coverage claims that OAT leaves 99.75% of combinations unexplored in a high-dimensional example, and that 96% of such analyses are flawed (2014 data). This is a press figure that conflicts with the paper's 42%; prefer the paper. — [UAB Divulga](https://ddd.uab.cat/pub/uabdivulga/uabdivulga_a2016m11/uabdivulga_a2016m11a6iENG.pdf)
- Saltelli A., Annoni P., "How to avoid a perfunctory sensitivity analysis," *EMS* 2010 (pre-2015 background). OAT is the most popular practice despite shortcomings that are known from the statistical literature. — [EPA HERO](https://hero.epa.gov/reference/1060594)
- Usher W., Barnes T., Moksnes N., Niet T., Open Research Europe 3:30, 2023, DOI 10.12688/openreseurope.15461.1. Historically, most ESOM SA has been OAT or scenario-based. The paper gives Morris-based GSA guidance with OSeMOSYS and a public workflow (KTH-dESA/esom_gsa). — [Open Research Europe](https://open-research-europe.ec.europa.eu/articles/3-30); [DOAJ](https://doaj.org/article/2fd372ac09894de6992d505b5bdbdf43)
- "The Value of Global Sensitivity Analysis for Energy System Modelling" (ETI-ESME case) **[authors/year unverified]**. Describes sensitivity scenarios as a crude, local, subjective OAT approach. GSA found only four parameters explaining most variance in total system cost. — [ResearchGate](https://www.researchgate.net/publication/322721974_The_Value_of_Global_Sensitivity_Analysis_for_Energy_System_Modelling)
- Yliruka M., Moret S., Shah N., *Comput. Chem. Eng.* 177:108287, 2023, DOI 10.1016/j.compchemeng.2023.108287. GSA that ranks modelling choices (spatial resolution) against input parameters. Resolution barely affects cost but is the leading factor for network capacities. — [arXiv 2208.07958](https://arxiv.org/abs/2208.07958); [Imperial Spiral](https://spiral.imperial.ac.uk/handle/10044/1/105535)
- "A Framework for Comparative Morris Global Sensitivity Analysis of Regional Energy System Models," *I2M* 25(4) **[details unverified]**. Relying on a single metric hides parameters that matter for other outputs. — [IIETA](https://www.iieta.org/journals/i2m/paper/10.18280/i2m.250406)
- "A framework for global sensitivity analysis in long-term energy systems" (TEMOA, 2025, *Energy*?) **[unverified]**. — [PDF](https://mlgp4climate.com/uploads/Articles/October%202025/A-framework-for-global-sensitivity-analysis-in-long-term-energy-sys_2025_Ene.pdf)
- Morris and SALib in an ESOM resolution study frame factor prioritisation and fixing. — [arXiv 2310.10518](https://arxiv.org/pdf/2310.10518)
- Ye et al. 2021 TPWRS, and the LLNL conference paper, note that local SA dominates distribution-system studies and global methods have received little attention. — [OSTI 1787216](https://www.osti.gov/pages/servlets/purl/1787216); [OSTI 1811215](https://www.osti.gov/servlets/purl/1811215)
- "Comparative Study of Global Sensitivity Analysis and Local Sensitivity Analysis in Power System Parameter Identification" **[details unverified]**. — [ResearchGate](https://www.researchgate.net/publication/373056117_Comparative_Study_of_Global_Sensitivity_Analysis_and_Local_Sensitivity_Analysis_in_Power_System_Parameter_Identification)

### Inferences
- The team's preliminary finding (OAT sweeps miss about 40% of variance due to interactions, i.e. 1 − ΣS_i ≈ 0.4) is a DR-specific, quantified instance of the Saltelli and Usher critiques. I found no DR paper reporting such a figure.
- Wei et al. 2020 (interactions stronger at design stage than operation stage) is a useful contrast: the team can test whether DR *program design* behaves like "design" (interaction-heavy).

### Gaps
- No DR-specific OAT critique located. Absence of evidence is from web search only.

## Q5. Any work on "operating envelopes", "regions where DR is profitable", or scenario discovery (PRIM, CART) for DR?

### Takeaway
Scenario discovery (PRIM and CART) is applied to long-term **electricity-infrastructure and energy-transition** scenarios, but **no DR or microgrid application was found**. Dalal et al.'s PCA-rotated PRIM is the closest methodological cousin of "box regions along active directions."

### Cited Findings
- Woodard D.L. et al., "Scenario Discovery Analysis of Drivers of Solar and Wind Energy Transitions Through 2050," *Earth's Future*, 2023, DOI 10.1029/2022EF003442. CART on the wind and solar share of generation; the top 5% is 200 of 3,988 solved scenarios. — [Wiley](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2022EF003442)
- "Determinants of energy futures—a scenario discovery method applied to cost and carbon emission futures for South American electricity infrastructure," *Environ. Res. Commun.*, 2019, DOI 10.1088/2515-7620/ab06de. PRIM on the 20% most expensive futures; fossil price and climate impacts are not significant determinants. — [IOP](https://iopscience.iop.org/article/10.1088/2515-7620/ab06de)
- Dalal S., Han B., Lempert R., Jaycocks A., Hackbarth A., "Improving scenario discovery using orthogonal rotations," *EMS*, 2013 (pre-2015 background). PCA rotation before PRIM, because vulnerabilities are not well described by axis-aligned boxes. About 16% improvement in a renewable-energy policy case. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1364815213001345); [RAND](https://www.rand.org/pubs/external_publications/EP51556.html)
- "Improving scenario discovery by bagging random boxes," *Technol. Forecast. Soc. Change*, 2016. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0040162516301238)
- Scenario-discovery figure using Rhodium (PRIM and CART), including a BECCS investment case: "vulnerable scenarios" with average electricity prices above 82 €/MWh **[source paper unverified]**. — [ResearchGate figure](https://www.researchgate.net/figure/Scenario-discovery-results-as-produced-by-PRIM-and-Cart-using-the-Rhodium-library-a_fig4_342063207)
- "Streamlining Energy Transition Scenarios to Key Policy Decisions," arXiv 2311.06625 **[details unverified]**. — [arXiv](https://arxiv.org/pdf/2311.06625)
- A search for "scenario discovery PRIM demand response OR flexibility" returned no relevant hits. — (search 2026-11-19; results were NREL DR value pages, scenario-MPC and TU Delft price-driven demand)

### Inferences
- Mapping a "DR-profitable region" with PRIM or CART in a (price-spread × solar × battery × elasticity) space, especially in the rotated active-variable coordinates, is apparently unpublished. It is a natural extension that combines Dalal et al. 2013 with active subspaces.
- Terminology warning: "operating envelope" in the DER literature usually means **dynamic operating envelopes** (network export and import limits for DER, e.g., in Australia). I did not search this, and the team should avoid the term or define it explicitly to prevent a clash.

### Gaps
- No search was run on "dynamic operating envelope", so its literature is not inventoried here.

## Combinations apparently unpublished

**Searches run on 2026-11-19 that returned no on-target paper** (web search; abstracts and landing pages only):
1. "Sobol sensitivity analysis demand response microgrid": only Huang et al. 2025 (IES, device efficiencies), islanded-MG power flow, and DC ship MG stability.
2. "global sensitivity analysis demand side management flexible loads variance-based": none on DSM.
3. "global sensitivity analysis" "demand response" Sobol rebound OR payback load shifting: none.
4. "FAST OR eFAST OR PAWN sensitivity analysis demand response price elasticity rebound": none.
5. "polynomial chaos expansion demand response uncertainty sensitivity" and "polynomial chaos" "demand response" dispatch/flexibility: none with DR, only PPF/OPF and flexibility-supply dispatch.
6. "active subspace power system demand response OR microgrid OR flexibility": none.
7. "active subspace uncertainty quantification power flow distribution network": none in power, only wind and aerospace.
8. "active subspace" power system dynamic parameter estimation / load model 2022–2024: only Ma et al. 2021 and citations of it.
9. "scenario discovery PRIM demand response OR flexibility energy system": none.
10. "Morris elementary effects demand response / demand flexibility / thermostatic loads / virtual power plant": none.
11. "Sobol sensitivity electric vehicle smart charging OR demand response peak reduction cost saving": none.
12. "global sensitivity analysis microgrid India demand response OR rural mini-grid Sobol OR Morris": none with GSA plus India.
13. Chinese query 需求响应 Sobol 全局灵敏度分析 微电网: only Huang et al. 2025.
14. "Sobol indices demand response potential uncertainty buildings air conditioning": building cooling GSA only, not DR value.

**Combinations that appear unpublished (from the above):**
- (a) **Active subspaces, or any gradient-based dimension reduction, applied to DR value or microgrid dispatch economics.** No hits. The nearest work is Ma et al. 2021 on load-model parameters and component models (battery, PV, wind). *Confidence: medium-high.*
- (b) **Sobol, Morris or Shapley GSA with DR program-design levers as inputs** (price trigger threshold, max shed fraction, participation rate, incentive/kWh, max consecutive event hours) **jointly with behavioural parameters** (elasticity, rebound/payback) **and exogenous and storage parameters** (load, price, solar, wind, battery), with the output being DR value (cost saving, peak reduction). No hits. The nearest is Huang et al. 2025, which uses device efficiencies only. *Confidence: medium.* Chinese databases and paywalled IEEE and Elsevier content were not exhaustively searched.
- (c) **A quantified OAT-versus-GSA interaction gap for DR** (e.g., "OAT misses ~40% of variance"). There are generic ESOM critiques but no DR-specific figure. *Confidence: medium.*
- (d) **Scenario discovery (PRIM/CART) for DR-profitable regions**, and in particular PRIM in active-subspace or rotated coordinates for DR. *Confidence: medium-high* for DR. Scenario discovery is common in long-term energy planning.
- (e) **Rebound and fatigue as GSA inputs in any DR study.** *Confidence: medium.* Fatigue modelling itself was rarely encountered.
- (f) **GSA or active subspaces for DR in an Indian microgrid context.** India appears only in OAT-style mini-grid sizing studies ([rural India mini-grid sizing](https://www.researchgate.net/publication/365273802_Sizing_solar-based_mini-grids_for_growing_electricity_demand_Insights_from_rural_India); [grid-connected hybrid green microgrid](https://www.sciencedirect.com/science/article/pii/S2090447921004573), whose methods are unverified). *Confidence: medium-high.*
- (g) **Using GSA or active-subspace results to *design* DR program parameters** (closing the loop from sensitivity to program design). No hits. *Confidence: medium.*

**Overall confidence: MEDIUM.** The method was general web search with roughly 40 queries and fetches, without IEEE Xplore, Scopus or Web of Science Boolean search, CNKI, or full-text access for most paywalled papers.

Before submission, the team should rerun these exact queries in Scopus and IEEE Xplore, for example:
- TITLE-ABS-KEY("demand response" AND (Sobol OR "global sensitivity" OR Morris OR "polynomial chaos" OR "active subspace"))
- TITLE-ABS-KEY(microgrid AND "active subspace")

They should also run a forward-citation check on Ma et al. 2021 (DOI 10.1109/TPWRS.2021.3078671) and Huang et al. 2025 (DOI 10.16183/j.cnki.jsjtu.2023.590), which are the two most likely routes to any newer competing paper.
