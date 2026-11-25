# Consumer Behaviour Models in Microgrid / Distribution-Level Demand Response (2010–2026)

Scope note: about 25 searches and fetches, November 2026. ScienceDirect and MDPI full texts returned HTTP 403, so several Elsevier/MDPI papers are known only from abstracts, RePEc/IDEAS records or search snippets. Each record says so. Items marked **[from memory, not verified this session]** are classic references I know well but did not re-check online here. Check their DOIs before citing. No DOI or number below is invented. If I could not confirm one, the record says "not verified".

Flag legend for the inventory (Section 6): RB = rebound, FT = fatigue, XE = elasticity matrix with cross-elasticity, DC = discomfort/benefit cost, CAL = calibration to field data, GSA = global sensitivity or uncertainty treatment, BAT = battery included, IN = India context. Y = yes, N = no, ? = could not verify (no full text seen).

---

## 1. How is rebound/payback modelled, which papers show new peaks, and how big is it empirically?

### Takeaway
Rebound is modelled in four ways, from simplest to richest:
- **Fixed fraction, next hour.** This is the team's current approach.
- **Parameterised delay and payback window.** Rebound starts *l* periods after the event and lasts *k* periods.
- **Multi-stage rebound.** Rebound is spread over several later slots.
- **Physics-based TCL / heat-pump thermal models.** Rebound comes out of thermal state recovery and load synchronisation.

Field data show that rebound magnitude and timing depend strongly on device type, event length and weather. Examples: a community programme where rebound produced a new peak 20% above baseline, and a heat-pump field study where net savings were cancelled after about 18 h. So a single "fixed fraction, next hour" assumption is not supported empirically.

### Cited Findings
**Modelling approaches**
- Residential heat-pump direct-control model with explicit parameters. The response is a delay of *l* periods followed by a payback of *k* periods, which together form the rebound. The authors present this as useful for distribution-network operational planning. Source: "Residential heat pump as flexible load for direct control service with parametrized duration and rebound effect", Applied Energy (PII S0306261916315975, c. 2017; authors and DOI not verified, full text 403). [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0306261916315975)
- Incentive-based integrated DR model that represents rebound with "multi-stage rebound theory" and fatigue with behavioural economics. It argues that earlier work ignored how rebound affects response potential in later time slots. Source: Zheng, Qi, Sun & Ai, "Integrated demand response considering substitute effect and time-varying response characteristics under incomplete information", Applied Energy 333 (2023). DOI not verified; PII S0306261922018517. Parameters are estimated by maximum likelihood under incomplete information (abstract fragment only). [IDEAS](https://ideas.repec.org/a/eee/appene/v333y2023ics0306261922018517.html); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0306261922018517)
- TCL population models. The control signal synchronises the loads, and that synchronisation drives the rebound. Source: "Rebound effects of demand-response management for frequency restoration" (authors not verified). The same work reports a *negligible* rebound impact in normal frequency-restoration operation. [ResearchGate](https://www.researchgate.net/publication/326047595_Rebound_effects_of_demand-response_management_for_frequency_restoration); [Semantic Scholar](https://www.semanticscholar.org/paper/Rebound-effects-of-demand-response-management-for-L%C3%BCtolf-Scherer/c80e5c2eae0b18cf1875dab8b585eaed87a471d8)
- Air-conditioning rebound quantification. AC loads in DR produce "sudden load increases" that put grid security at risk. Source: "Quantitative method and influencing factors analysis of demand response performance of air conditioning load with rebound effect", Building Simulation (Springer), 2024, DOI 10.1007/s12273-024-1208-4 (DOI taken from the URL slug). [Springer](https://link.springer.com/article/10.1007/s12273-024-1208-4)
- Quantitative TCL DR analysis (arXiv 2110.12345) came up in searches. I did not open it. [arXiv](https://arxiv.org/pdf/2110.12345)

**Rebound creating new peaks, and how it is mitigated**
- Community DR programme (Canada, NRCan CanmetENERGY report 2012-228). The rebound "generates a new peak 20 per cent greater than that in the baseline." [NRCan PDF](https://ressources-naturelles.canada.ca/sites/www.nrcan.gc.ca/files/canmetenergy/files/pubs/2012-228.pdf)
- "Mitigating Rebound Effect of Demand Response using Battery Energy Storage and Electric Water Heaters" (c. 2019; authors and venue not verified). Rebound "can create peak shifting or peaks greater than the original system peaks". Mitigation uses BESS and water heaters. [ResearchGate](https://www.researchgate.net/publication/336724593_Mitigating_Rebound_Effect_of_Demand_Response_using_Battery_Energy_Storage_and_Electric_Water_Heaters)
- US patent 9287711 (volt/VAR control). Reduces the pre-rebound peak and raises the post-rebound trough using conservation voltage reduction. [USPTO](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9287711)
- Müller & Jansen, "Large-Scale Demonstration of Precise Demand Response Provided by Residential Heating Systems", arXiv:1806.07670 (2018), DOI 10.48550/arXiv.1806.07670. Field demonstration with more than 300 heat-pump buildings. Load reductions were 40–65% of aggregate load, and the abstract says "the rebound can be damped efficiently." [arXiv](https://arxiv.org/abs/1806.07670)
  - A search snippet attributed a "30–50% time-shifted rebound peak" with 141 buildings to a related version (ResearchGate 331148175). The arXiv abstract does not contain this number, so it is **unverified**. [ResearchGate](https://www.researchgate.net/publication/331148175_Large-scale_demonstration_of_precise_demand_response_provided_by_residential_heat_pumps)

**Empirical rebound magnitudes**
- Rigaux, Hamels & Ovaere, "The proof of the pudding is in the heating: A field experiment on household engagement with heat pump flexibility", Energy Economics 148 (2025), DOI 10.1016/j.eneco.2025.108565. Setup: 9 heat pumps near Ghent, 287 interventions.
  - Power fell by about 250 W per unit at the start of an event.
  - Net savings reached zero after about 18 h, followed by a net rebound period.
  - Net result was about 1 kWh saved per event, stabilising 36 h after the event start.
  - Colder weather increased both the available flexibility and the rebound.
  - Indoor temperature was 0.38 °C lower on average, and households manually overrode 19% of interventions.
  [IDEAS](https://ideas.repec.org/a/eee/eneeco/v148y2025ics0140988325003895.html)
- UK heat-pump DR trial (Crawley et al., Building Services Engineering Research & Technology, 2023, DOI 10.1177/01436244221145871, from the URL). A spike in aggregated consumption appeared when heat pumps restarted (the "recovery period"). No single percentage was reported in what I saw. [SAGE](https://journals.sagepub.com/doi/10.1177/01436244221145871)
- Conflicting evidence. A search summary said one Belgian study found a 74% cut in heat-pump consumption during blocking with no significant rebound. I could not confirm which study this was. Contrast it with Rigaux et al. above. **Unverified.**
- A trial evaluation of smart heat pumps and batteries at substation-feeder level (Journal of Cleaner Production, PII S0959652623009186, 2023) came up but I did not read it. [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0959652623009186)

### Inferences
- The team's "fixed fraction, next hour" rebound is the crudest of the four model classes. Field data (Rigaux et al. 2025) show the payback lasting 18–36 h for thermal loads, with weather-dependent size. A more defensible low-cost upgrade is a two-parameter rebound: a fraction *ρ* of shed energy spread over a window of *k* hours with a decay kernel. Both *ρ* and *k* can then be treated as uncertain inputs in the GSA.
- Plausible ranges for *ρ* run from near 0 (Müller & Jansen: rebound "can be damped"; the unverified 74%-no-rebound study) to about 1 (energy-neutral shift of thermal loads; Rigaux et al. show near-complete payback, with only about 1 kWh net saved). A rebound *above* the shed energy at peak time, i.e. a new peak, is reported for a community programme (+20% over the baseline peak, NRCan). Treat these as indicative bounds, not a fitted distribution.

### Gaps
- I found no meta-analysis that gives a distribution of rebound fractions across many field trials. Searches tried: "empirical rebound after demand response event measured percent", "rebound effect payback demand response new peak".
- No Indian field measurement of rebound (for example from AC-based DR in Delhi) was found.

---

## 2. How is DR fatigue modelled, which papers include it in scheduling, and what is the empirical evidence?

### Takeaway
Fatigue modelling in the scheduling literature is young, and the parameters are mostly assumed:
- caps on total DR duration or number of events,
- a fatigue index or penalty in home energy management,
- participation status or probability that drops with repeated calls,
- most recently, history-decay "memory" models with a half-life.

The strongest field evidence on fatigue is largely **null**:
- Hofmann & Lindberg (2024) found that the 2.92% high-price-hour reduction "did not diminish significantly after repeated interventions".
- Octopus Saving Sessions reported fairly constant participation of 57–71%.

So fatigue parameters used in optimisation papers are not well grounded in data.

### Cited Findings
**Modelling papers**
- "Uncertainty-aware day-ahead scheduling of microgrids considering response fatigue: An IGDT approach", Applied Energy (2022), PII S0306261922000873. Authors and DOI not verified (403); an accepted manuscript is held at Universidad de Jaén's repository. Fatigue and renewable/demand uncertainty are handled together with information-gap decision theory. Fatigue is limited by bounding the total duration of DR signals. [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0306261922000873); [UJaen preprint](https://ruja.ujaen.es/server/api/core/bitstreams/8d64fbde-b00a-4fdc-94f3-7a1f0e7550d3/content)
- "A Stochastic Home Energy Management System Considering Satisfaction Cost and Response Fatigue", IEEE conference paper, IEEE Xplore document 7984899 (c. 2017; authors and DOI not verified). Introduces a fatigue index in a stochastic HEMS with EV and RES uncertainty, together with a satisfaction cost. Reports lower cost and lower fatigue. [IEEE Xplore](https://ieeexplore.ieee.org/document/7984899/)
- "Analyses on the impact of consumers' participation by demand response for flexibility procurement" (Elsevier, likely Sustainable Energy, Grids and Networks, PII S235246772300245X, 2023; authors and DOI not verified). Real-time-pricing model that minimises consumer cost and maximises aggregator profit, with fatigue in the consumers' participation status. [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S235246772300245X)
- Ding et al., "An Adaptive Selection Strategy for an Incentive-Based Integrated Demand Response Considering a Dynamic Participation Rate and Stochastic Response Deviation", IET Generation, Transmission & Distribution, 2026, DOI 10.1049/gtd2.70299 (from the URL). According to the search summary, it notes that existing user models mostly use *static* parameters for substitution, fatigue and rebound. [Wiley](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/gtd2.70299)
- "History-Dependent Demand Response Scheduling for Active Distribution Networks with High Photovoltaic Penetration", Energies 19(22):5549 (2025/2026 per URL; authors not verified, 403). Node-level history-dependent model with a history-decay coefficient and a memory half-life τ_F ("decay timescale of activation memory"). A related summary describes a feedback mechanism in which aggregator satisfaction and accumulated fatigue reduce the next period's deliverable DR capacity. This is the closest match to "exponential decay with recovery". **Equations and parameter values not seen.** [MDPI](https://www.mdpi.com/1996-1073/19/22/5549)
- Zheng et al. 2023 (Applied Energy 333) models fatigue via behavioural economics, alongside multi-stage rebound. See Section 1. [IDEAS](https://ideas.repec.org/a/eee/appene/v333y2023ics0306261922018517.html)
- A useful contrast is a Frontiers in Energy Research 2026 microgrid paper with an endowment-effect (loss-aversion) DR model. It states that its formulation is *not* intended to capture response fatigue from repeated participation. This helps separate per-event loss aversion from cumulative fatigue. [Frontiers](https://www.frontiersin.org/journals/energy-research/articles/10.3389/fenrg.2026.1884900/full)

**Empirical fatigue evidence**
- Hofmann, M. & Lindberg, K.B. (2024). "Evidence of households' demand flexibility in response to variable hourly electricity prices – Results from a comprehensive field experiment in Norway". Energy Policy 184, 113821. DOI 10.1016/j.enpol.2023.113821.
  - 3,746 highly electrified households, hourly price signals with day-ahead notice, three winter months, run as a reward scheme.
  - Average reduction of **2.92%** in high-price hours.
  - The response "did not diminish significantly after repeated interventions".
  - Response was larger for short peak periods and for prices above 15 NOK/kWh.
  [IDEAS](https://ideas.repec.org/a/eee/enepol/v184y2024ics0301421523004068.html)
- A 2025 TU Delft MSc thesis replicating Hofmann & Lindberg describes the iFlex experiment as an RCT (Dec 2020 – Mar 2021, 3,746 households). It finds the response is disproportionately driven by financially constrained households, and it has a section "Response Fatigue and Cumulative Exposure" whose results I did not see. [TU Delft record](https://repository.tudelft.nl/record/uuid:329f8d6c-cc06-47fa-a491-4fbd35383e90)
- **UK Demand Flexibility Service (DFS) 2022/23**
  - NESO household engagement evaluation: only 4% of survey respondents took part in all or nearly all turn-down events. A section heading reads "little change in participation over time" (figures not seen). [NESO PDF](https://www.neso.energy/document/282981/download)
  - Octopus Saving Sessions (supplier's own analysis, likely favourable): participation was "constant over the period between 57-71%" and response was sustained through winter. [Octopus PDF](https://octoenergy-production-media.s3.amazonaws.com/documents/Octopus_Energy_Saving_Sessions_Analysis.pdf)
  - Octopus–National Grid ESO Domestic Scarcity Reserve trial (2022): repeat events show "some evidence of stabilising participation". Per-kWh incentives produced higher participation and deeper response than the standard incentive. [Trial PDF](https://octoenergy-production-media.s3.amazonaws.com/documents/OE-NGESO_Domestic_Scarcity_Reserve_Trial_Results_vSEND_v2.pdf)
  - Carbon Brief: mean opt-in turndown of about 0.2 kW, similar on cold and mild days. [Carbon Brief](https://www.carbonbrief.org/qa-how-great-britains-demand-flexibility-service-is-cutting-costs-and-co2-emissions)
  - Metcalfe et al. (Nov 2023), "The Impact of Demand Response on Energy Consumption and Economic Welfare", J-PAL working paper WP4776. An academic DFS study; it notes participants were not penalised for failing to reduce demand. [J-PAL PDF](https://www.povertyactionlab.org/sites/default/files/research-paper/WP4776_Impact-of-demand-response-on-energy-and-welfare_Metcalfe-et-al_Nov2023.pdf)
- **US CPP pilots**
  - SMUD SmartPricing Options final evaluation (Sept 2014): 23 critical-peak days over two summers. Opt-in CPP gave about 25% peak-period reduction (per the RMI summary). Raising the critical-peak price by about 60% was estimated to increase the percentage load reduction by about 20%. [DOE PDF](https://www.energy.gov/sites/prod/files/2017/08/f36/SMUD_SmartPricingOptionPilotEvaluationFinalCombo11_5_2014.pdf); [RMI](https://rmi.org/blog_2015_04_21_california_utility_explores_time_sensitive_electricity_pricing/)
  - BGE Smart Energy Pricing pilot, summer 2008 (report dated 28 April 2009): 12 critical days, about 32.5% average peak reduction on critical days and 4.4% on non-critical days. The report measured "persistence", but I did not see those results. [BGE report](http://www.ambientdevices.com/images/pdf/BGESEPSummer2008Report-05_05_09.pdf)
  - OG&E: **no source found** in this session.
- Indirect fatigue/comfort evidence: households overrode 19% of heat-pump interventions, more often when the temperature drop was larger (Rigaux et al. 2025). This links override probability to discomfort. [IDEAS](https://ideas.repec.org/a/eee/eneeco/v148y2025ics0140988325003895.html)

### Inferences
- The modelling literature treats fatigue as important. The best-identified field evidence (iFlex RCT; Octopus constant participation) shows little or no fatigue over a single winter with modest event frequency. A defensible GSA range for a fatigue decay rate should therefore **include zero** as a lower bound.
- Programme design matters: SMUD and others cap event counts and hours, so these programmes may not reveal fatigue at higher event frequencies. Fatigue may appear only beyond the event counts these trials tested. That is an extrapolation and should be flagged as such.
- Fatigue and comfort-driven override (19% overrides tied to temperature drop) are distinct mechanisms. A model can represent the second as an override probability that depends on a discomfort state, rather than as time-based decay.

### Gaps
- I found no paper that fits a fatigue decay or recovery rate to field data. Searches tried: "demand response fatigue model microgrid scheduling participation decay", "\"response fatigue\" demand response aggregator model rebound elasticity uncertainty", the UK DFS evaluation, and the US CPP persistence reports.
- OG&E SmartHours persistence results and Indian fatigue evidence were not found.
- The equations and values of the Energies 2025/26 history-decay model were not accessible (403).

---

## 3. Elasticity matrices (Kirschen 2000, Aalami 2010/2011, extensions) and empirical short-run elasticities, especially for India

### Takeaway
The dominant DR-simulation formalism is the 24×24 self/cross price-elasticity matrix (Kirschen et al. 2000), embedded in a customer-benefit function by Aalami et al. 2010. Later work extended it with nonlinear forms (power, exponential, logarithmic). The elasticity values used are usually assumed rather than estimated; one source notes that the original authors "did not clearly show how they determined the elasticities".

Empirically:
- Short-run hourly elasticities in field data are small.
- Indian residential elasticities are long-run or annual, range from −0.12 to −0.83, and come from non-ToU tariffs.
- I found no Indian ToU or hourly self/cross elasticity estimate.

### Cited Findings
**Elasticity-matrix formalism**
- Kirschen, Strbac, Cumperayot & de Paiva Mendes, "Factoring the elasticity of demand in electricity prices", IEEE Trans. Power Systems 15(2):612–617, 2000. **[from memory, not verified this session; DOI believed to be 10.1109/59.867149]**. A secondary source confirms it proposed "a matrix approach of self and cross-elasticities" and adds that the authors did not clearly show how they determined the elasticities. [ADME doc](https://www.adme.com.uy/db-docs/Docs_secciones/nid_150/DR_p003_EDRyTOU.pdf)
- Aalami, Parsa Moghaddam & Yousefi, "Demand response modeling considering Interruptible/Curtailable loads and capacity market programs", **Applied Energy 87(1):243–250, 2010** (volume and pages verified via the IDEAS URL; DOI not verified). Note: the brief's "2011 (Applied Energy)" may be a year mix-up. The well-known Applied Energy paper is the 2010 one. [IDEAS](https://ideas.repec.org/a/eee/appene/v87y2010i1p243-250.html)
- Aalami, Parsa Moghaddam & Yousefi, "Modeling and prioritizing demand response programs in power markets", Electric Power Systems Research 80(4):426–435, 2010. **[volume and pages from memory, not verified]**. Self and cross elasticity, with cross elasticity ("multi period sensitivity") always positive. [Bohrium record](https://www.bohrium.com/paper-details/modeling-and-prioritizing-demand-response-programs-in-power-markets/811823473075683329-4109)
- Aalami, Parsa Moghaddam & Yousefi, "Evaluation of nonlinear models for time-based rates demand response programs", Int. J. Electrical Power & Energy Systems 65:282–290, 2015 (from a search-result citation; DOI not verified). [ADME doc](https://adme.com.uy/db-docs/Docs_secciones/nid_150/DR_p005_FlexModelingInCompetiveMarkets.pdf)
- "Nonlinear Modeling of the Demand Response Programs in the Power Systems, Considering Indefinite Consumer Participation" (IAU journal) develops power, exponential and logarithmic DR models based on price elasticity and the customer profit function (attributed to Bahrami & Moradian in a search summary; not verified). [IAU](https://sanad.iau.ir/en/Journal/teeges/Article/1106622/FullText)
- Qu et al. (2018), "price elasticity matrix of demand in power system considering demand response programs" (cited in search results; venue not verified). A 2019 Springer paper (J. Control Autom. Electr. Syst., DOI 10.1007/s40313-019-00517-3 from the URL) notes that the matrix approach "disregarded the weekly availability for allocating the shifted demand". [Springer](https://springerlink.bibliotecabuap.elogim.com/10.1007/s40313-019-00517-3)
- A review of microgrid DR models (Renewable & Sustainable Energy Reviews, DOI 10.1016/j.rser.2018.06.017 per the UTS file name) describes price-elasticity/customer-benefit DR with self- and cross-elasticity terms and battery charge/discharge limits. [UTS PDF](https://opus.lib.uts.edu.au/bitstream/10453/131376/4/10.1016j.rser.2018.06.017.pdf)
- Politecnico di Torino post-print on time-of-use DR in an isolated microgrid with storage, using the elasticity/benefit framework (venue not verified). [PoliTo](https://iris.polito.it/bitstream/11583/2927968/1/Post-Print_ImplementingTime-of-UseDemandRespons.pdf)
- A Polish study estimates self and cross elasticities from zonal-tariff load profiles: Energies 12(22):4317, 2019. This is a rare example of empirically estimated cross-elasticity. [IDEAS](https://ideas.repec.org/a/gam/jeners/v12y2019i22p4317-d286335.html)

**Empirical response to time-varying prices (international)**
- Arcturus (Faruqui & Sergici, 2013/14): 34 pilots, 163 treatments. Peak reduction is log-linear in the peak-to-off-peak price ratio and larger with enabling technology. [CPUC PDF](https://files.cpuc.ca.gov/gopher-data/energy_division/TVP/2014%20Arcturus_312442_1_En_4_Chapter_Online.pdf); [Springer chapter](https://link.springer.com/content/pdf/10.1007%2F978-1-4471-6281-0_4.pdf)
- Arcturus 2.0 (Faruqui & Warner, 2017): 63 pilots, 337 treatments. Arcturus 1.0 projects larger reductions than 2.0 until the price ratio reaches about 4. [CPUC PDF](https://webproda.cpuc.ca.gov/-/media/cpuc-website/divisions/energy-division/documents/electric-rates/2017-electric-rate-forum/2017-arcturus-2-0-10122017.pdf)
- Kahn-Lang, Zhu, Palmer & Cappers (2025), RFF Working Paper 25-04: 140 analyses from 39 papers. Average peak reduction from time-based rates is **16%**. The authors argue most earlier reviews report uncertainty poorly. [RFF PDF](https://media.rff.org/documents/WP_25-04_vSszGzz.pdf)
- Irish CER smart-meter trial (2009–10): ToU plus in-home display plus bills reduced residential peak by **8.8%** and total use by 2.5%. For SMEs the figures were 2.2% peak and 0.3% total, not significant. [Silicon Republic](https://www.siliconrepublic.com/?p=459380); ESRI analyses: [ESRI WP508](https://www.esri.ie/system/files/publications/WP508.pdf), [Di Cosmo et al., Energy Journal 35(2) exec summary](https://iaee.org/ej/ejexec/35-2_06%20Di%20Cosmo%20ExecSummary%2012-096%20Templated.pdf)
- Low Carbon London dynamic ToU trial: a robust average load reduction of about **0.05 kW/household** (about 50 W). [Ofgem LCL report](https://www.ofgem.gov.uk/ofgem-publications/90886/2.lclinfluencingcustomerprofilesandnewinteractions.pdf)
- iFlex Norway: 2.92% reduction in high-price hours (see Section 2). [IDEAS](https://ideas.repec.org/a/eee/enepol/v184y2024ics0301421523004068.html)

**India**
- Nirmala, Jain & Gupta (IGIDR working paper): residential price elasticity of **−0.12** under increasing block tariffs, with an inverted-U relation to income. [IGIDR](http://www.igidr.ac.in/igidr-publicationprice-responsiveness-household-electricity-demand-increasing-block-tariffs-evidence-india-nirmala-manisha-jain-disha-gupta/)
- "One price doesn't fit all: An examination of heterogeneity in price elasticity of residential electricity in India", Energy Economics (2019), PII S0140988319301720 (authors not verified). NSSO 2005–12 data, average **−0.39**, with large variation by state, urban/rural setting and income. [ScienceDirect](https://sciencedirect.com/science/article/pii/S0140988319301720)
- "Estimation of income and price elasticities of Indian electricity demand", The Electricity Journal (2023), PII S1040619023000520. Data 1981–2020; aggregate **−0.66**, residential **−0.83**, industrial **−0.63** (aggregate sector data). [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1040619023000520)
- "A time varying approach on the price elasticity of electricity in India during 1975–2013", Energy (2019), PII S0360544219311727. Kalman filter, aggregate **−0.21**; describes demand as "supply driven". [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0360544219311727)
- "An analysis of elasticity of electricity demand in West Bengal, India", Energy Policy (2017/18), PII S0301421517308571 (numbers not seen). [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0301421517308571)
- Filippini & Pachauri, "Elasticities of electricity demand in urban Indian households" (ETH; Energy Policy 2004 **[venue and year from memory]**). About 30,000 urban households; price increases alone may not curb residential demand much. [ETH PDF](https://www.research-collection.ethz.ch/server/api/core/bitstreams/cbe82e5b-8c8e-472c-ad48-4879f526eb0a/content)
- "Elasticities of electricity demand in India", Energy Policy (1999), PII S0301421599000117. [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0301421599000117)

### Inferences
- The Indian estimates are annual or long-run own-price elasticities under block tariffs (−0.12 to −0.83). They are not hourly short-run self-elasticities. Plugging −0.4 straight into a 24×24 hourly matrix overstates within-day response. The team should label any India-based elasticity range as a transferred assumption.
- Field ToU and CPP responses convert to modest implied hourly elasticities: Irish 8.8%, iFlex 2.92%, a 16% meta-average, with larger values for CPP and enabling technology. This supports a GSA range for self-elasticity roughly between −0.05 and −0.3. That is my inference from these magnitudes, not a value reported by any source. Cross-elasticity has almost no empirical basis.

### Gaps
- No India-specific ToU, hourly self-elasticity or cross-elasticity estimate was found. Searches tried: "price elasticity electricity demand India time-of-use residential estimate", "India demand response pilot Tata Power Delhi BESCOM".
- No study was found that estimates a full 24×24 cross-elasticity matrix from smart-meter field data. The Polish Energies 2019 paper is the closest.
- The DOIs for Kirschen 2000 and Aalami EPSR 2010 were not re-verified.

---

## 4. Customer discomfort / benefit functions used in DR optimisation

### Takeaway
There are three families:
- **Benefit (utility) functions.** The Aalami customer-benefit function is built around the elasticity matrix. Quadratic utility functions are common in real-time-pricing game models, such as Samadi et al. 2010 and Li, Chen & Low 2011, both from memory.
- **Discomfort or dissatisfaction penalties.** These are usually quadratic in the deviation from the preferred load or temperature, or linear in curtailed or shifted energy.
- **Satisfaction indices.** These appear as an objective or constraint in multi-objective microgrid scheduling.

The coefficients are almost never calibrated to field data. The best empirical anchor I found is the comfort/override relation in Rigaux et al. (2025).

### Cited Findings
- Aalami-type customer-benefit function combined with the elasticity matrix, used in microgrid DR models (RSER review, Torino microgrid ToU paper). [UTS PDF](https://opus.lib.uts.edu.au/bitstream/10453/131376/4/10.1016j.rser.2018.06.017.pdf); [PoliTo](https://iris.polito.it/retrieve/handle/11583/2927968/524701)
- Microgrid operator report: load shifting, appliance power reduction and shedding all cause customer discomfort, and incentives are recommended to compensate. [CORE PDF](https://core.ac.uk/download/287725202.pdf)
- Scientific Reports 2024, "Optimization scheduling of microgrid comprehensive demand response load considering user satisfaction". Two-objective price/incentive model reporting +9.51% in overall user satisfaction and +27.24% in user demand response. The form of the cost function was not seen. [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11239861/)
- Stochastic HEMS with satisfaction cost and fatigue index (IEEE Xplore document 7984899; see Section 2). [IEEE Xplore](https://ieeexplore.ieee.org/document/7984899/)
- Smart-household DR with a microgrid (arXiv:1907.03641) and joint microgrid investment and operation (arXiv:1511.01984). These came up in the search but I did not read them. [arXiv 1907.03641](https://arxiv.org/pdf/1907.03641); [arXiv 1511.01984](https://arxiv.org/pdf/1511.01984)
- Energy-disutility modelling for agile DR (US patent 9235847). [USPTO](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9235847)
- Empirical comfort anchor from Rigaux et al. (2025): indoor temperature 0.38 °C lower on average, 19% override rate, with overrides more likely for larger temperature drops. [IDEAS](https://ideas.repec.org/a/eee/eneeco/v148y2025ics0140988325003895.html)
- **[from memory, not verified this session]** Samadi, Mohsenian-Rad, Schober, Wong & Jatskevich, "Optimal real-time pricing algorithm based on utility maximization for smart grid", IEEE SmartGridComm 2010: quadratic utility with a saturation point. Li, Chen & Low, "Optimal demand response: Problem formulation and deterministic case", IEEE PES General Meeting 2011: concave utility in consumption. Verify before citing.

### Inferences
- The team's simulator has no discomfort cost. Adding a quadratic penalty *c·(ΔL)²*, or a temperature-deviation penalty for TCLs, would align it with standard practice. Its coefficient *c* is a natural uncertain input for the GSA, because the literature does not constrain it empirically.

### Gaps
- No field-calibrated discomfort-cost coefficient (₹ or $ per kWh² or per °C·h) was found. Searches tried: "microgrid demand response customer dissatisfaction cost quadratic benefit function", plus the fatigue/satisfaction searches above.

---

## 5. Open datasets for calibration

### Takeaway
For fatigue and short-run price response, the best open dataset is iFlex (Norway, hourly, randomised, with surveys). The Irish CER trial and Low Carbon London provide ToU/dynamic-ToU smart-meter data. I found no open Indian household-level DR or ToU dataset.

### Cited Findings
- **iFlex dataset.** Hofmann, M. & Siebenbrunner, T. (2023), "A rich dataset of hourly residential electricity consumption data and survey answers from the iFlex dynamic pricing experiment", Data in Brief, DOI 10.1016/j.dib.2023.109571.
  - Contents: hourly consumption for all participants, three surveys (appliances, demographics, flexibility attitudes) and temperature data.
  - Hosted on Zenodo (v2, 24 March 2023, `data_hourly.csv` of about 1.1 GB).
  [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10539631/); [Zenodo](https://zenodo.org/records/8248802)
- **Second Norwegian dataset.** Hofmann et al., Data in Brief vol. 51 (2023): hourly metered consumption from Oct 2020 to Mar 2022 for 1,136 residential consumers, plus energy-crisis survey answers. Useful for natural price-shock response. [DOAJ](https://doaj.org/article/0d58d6bbe20046afb0c66d2375af8189); [EconBiz record of the crisis paper](https://www.econbiz.de/Record/residential-demand-response-and-dynamic-electricity-contracts-with-hourly-prices-a-study-of-norwegian-households-during-the-2021-22-energy-crisis/10014349872)
- **iFleks household and business survey data** on Zenodo (record 15063303). [Zenodo](https://zenodo.org/records/15063303)
- **Irish CER smart-metering trial (2009–10):** ToU tariffs with randomised control and treatment groups. ESRI notes participants self-selected, so results do not generalise to the full population. [ESRI](https://www.esri.ie/system/files/publications/WP508.pdf)
- **Low Carbon London dynamic ToU trial** (UK Power Networks): described as the first large-scale dynamic ToU domestic tariff trial in GB. [Ofgem](https://www.ofgem.gov.uk/ofgem-publications/90886/2.lclinfluencingcustomerprofilesandnewinteractions.pdf)
- **Pecan Street:** not checked this session. It is known to offer appliance-level US data with academic access, but this is **from memory and unverified**.
- **India:**
  - The Tata Power-DDL / AutoGrid residential DR pilot ran with 4,000 smart-metered customers (phase 1 to Sept 2021, including AC-based automated DR). I found no published outcomes or open data. [EAI](https://www.eai.in/first-pilot-demand-response-program-in-india-development-execution-and-way-forward); [Enlit](https://www.enlit.world/library/demand-response-programme-to-manage-peak-load-in-india-s-largest-city)
  - The LBNL/TPDDL/Honeywell C&I ADR project covered 167 buildings and more than 25 MW of enrolled peak, with a potential average curtailment of about 10% of peak. These are preliminary results, not an open dataset. [LBNL](https://emp.lbl.gov/publications/findings-advanced-demand-response); [LBNL Delhi potential study](https://emp.lbl.gov/publications/estimation-potential-and-value-demand)

### Inferences
- iFlex is the natural dataset for calibrating (i) a short-run price response and (ii) the presence or absence of fatigue across repeated events, since it has known event timing. It is Norwegian, winter and electric-heating data, so transfer to an Indian summer AC-peak microgrid is weak and must be stated as a limitation.

### Gaps
- No open Indian smart-meter ToU or DR dataset was found. Searches tried: the India DR pilot searches above. Confidence: medium. Government smart-meter programme data may exist but not openly.
- Current access terms for Pecan Street and London LCL were not verified.

---

## 6. Which papers combine rebound + fatigue + elasticity, and which treat behaviour as uncertain inputs in a sensitivity study? (with full inventory)

### Takeaway
Only a handful of papers combine two of the three mechanisms:
- Zheng et al. 2023: rebound + fatigue + substitution.
- The IGDT microgrid paper 2022: fatigue + uncertainty.
- Ding et al. 2026: dynamic participation + stochastic deviation.

I found **no** paper that combines rebound, fatigue and an elasticity matrix and then runs variance-based global sensitivity analysis (Sobol) or active subspaces on those behavioural parameters. Where uncertainty is treated, it uses IGDT, stochastic or robust scheduling, or maximum-likelihood estimation, not GSA.

### Cited Findings
- A 2026 IET GTD paper (Ding et al.) states that existing user models mostly use static parameters for substitution, fatigue and rebound. [Wiley](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/gtd2.70299)
- A search summary of a 2026 paper said current models capture fatigue *or* rebound but do not represent remaining deliverable power at node level (Energies 19(22):5549). [MDPI](https://www.mdpi.com/1996-1073/19/22/5549)
- "Demand response performance and uncertainty: A systematic literature review" (2022, ResearchGate 360546885; venue not verified) is relevant to uncertainty treatment in DR. I did not read it. [ResearchGate](https://www.researchgate.net/publication/360546885_Demand_response_performance_and_uncertainty_A_systematic_literature_review)
- "Holistic modeling framework of demand response considering multi-timescale uncertainties for capacity value estimation" (OSTI 1571917). Relevant to uncertainty treatment; not read. [OSTI](https://www.osti.gov/biblio/1571917)
- A GSA search ("global sensitivity analysis Sobol demand response price elasticity uncertainty customer behaviour") returned only general Sobol papers and economics applications. Example: Harenberg et al., "Uncertainty quantification and global sensitivity analysis for economic models", Quantitative Economics 2019. No DR-specific result. [Econometric Society PDF](https://www.econometricsociety.org/publications/quantitative-economics/2019/01/01/Uncertainty-quantification-and-global-sensitivity-analysis-for-economic-models/file/QE866.pdf)

### Paper inventory (flags: RB / FT / XE / DC / CAL / GSA / BAT / IN)

| # | Citation (year, venue, DOI/URL) | What it models | Empirical numbers | RB | FT | XE | DC | CAL | GSA | BAT | IN |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Kirschen, Strbac, Cumperayot, de Paiva Mendes, 2000, IEEE TPWRS 15(2):612–617, DOI 10.1109/59.867149 **[from memory, unverified]** | Self/cross elasticity matrix for price-responsive demand | none (assumed values) | N | N | Y | N | N | N | N | N |
| 2 | Aalami, Parsa Moghaddam, Yousefi, 2010, Applied Energy 87(1):243–250, [IDEAS](https://ideas.repec.org/a/eee/appene/v87y2010i1p243-250.html); DOI not verified | I/C and capacity-market DR via elasticity plus customer-benefit function | assumed elasticities | N | N | Y | Y (benefit) | N | N | N | N |
| 3 | Aalami, Parsa Moghaddam, Yousefi, 2010, EPSR 80(4):426–435 **[vol/pages from memory]**, [Bohrium](https://www.bohrium.com/paper-details/modeling-and-prioritizing-demand-response-programs-in-power-markets/811823473075683329-4109) | Modelling and prioritising TOU/CPP/RTP/incentive DR programmes | assumed | N | N | Y | Y (benefit) | N | N | N | N |
| 4 | Aalami, Parsa Moghaddam, Yousefi, 2015, IJEPES 65:282–290 (DOI not verified) | Nonlinear (power/exp/log) TBR DR models | assumed | N | N | Y | Y | N | N | N | N |
| 5 | Zheng, Qi, Sun, Ai, 2023, Applied Energy 333, [IDEAS](https://ideas.repec.org/a/eee/appene/v333y2023ics0306261922018517.html) (DOI not verified) | Integrated DR with substitution, multi-stage rebound, fatigue, MLE under incomplete information | not seen | Y | Y | ? (substitution) | ? | ? (MLE) | ? (uncertainty, not GSA) | ? | N |
| 6 | IGDT microgrid day-ahead scheduling with response fatigue, 2022, Applied Energy, PII S0306261922000873, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0306261922000873) (authors/DOI not verified) | Fatigue as a bound on total DR duration; IGDT robustness | not seen | ? | Y | ? | ? | N | Y (IGDT, not GSA) | ? | N |
| 7 | Stochastic HEMS with satisfaction cost and response fatigue, c. 2017, IEEE conf., [Xplore 7984899](https://ieeexplore.ieee.org/document/7984899/) (authors/DOI not verified) | Fatigue index plus satisfaction cost, EV and RES uncertainty | not seen | ? | Y | ? | Y | N | Y (stochastic) | ? | N |
| 8 | Consumers' participation in DR for flexibility procurement, 2023, Elsevier PII S235246772300245X, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S235246772300245X) | RTP; consumer cost and aggregator profit; fatigue in participation status | not seen | ? | Y | ? | ? | N | ? | ? | N |
| 9 | Ding et al., 2026, IET GTD, DOI 10.1049/gtd2.70299 (from URL) | Incentive IDR with dynamic participation rate and stochastic response deviation | not seen | ? | Y (dynamic participation) | ? | ? | ? | Y (stochastic) | ? | N |
| 10 | History-dependent DR scheduling for ADN with high PV, 2025/26, Energies 19(22):5549, [MDPI](https://www.mdpi.com/1996-1073/19/22/5549) (authors not verified) | History-decay activation memory (half-life τ_F), deliverable capacity | not seen | ? | Y (decay) | ? | ? | ? | ? | ? | N |
| 11 | Residential heat pump direct control with parametrised duration and rebound, c. 2017, Applied Energy, PII S0306261916315975 (authors/DOI not verified) | Delay *l* plus payback *k* rebound for distribution planning | not seen | Y | N | N | ? | ? | N | N | N |
| 12 | Rebound effects of DR management for frequency restoration, c. 2018, [ResearchGate](https://www.researchgate.net/publication/326047595_Rebound_effects_of_demand-response_management_for_frequency_restoration) (authors not verified) | TCL population, synchronisation-driven rebound | rebound negligible in normal operation | Y | N | N | N | N | N | N | N |
| 13 | Mitigating rebound using BESS and EWH, c. 2019, [ResearchGate](https://www.researchgate.net/publication/336724593_Mitigating_Rebound_Effect_of_Demand_Response_using_Battery_Energy_Storage_and_Electric_Water_Heaters) | Rebound-induced new peaks, BESS/EWH mitigation | rebound peaks can exceed original peaks (qualitative) | Y | N | N | N | ? | N | Y | N |
| 14 | AC-load DR with rebound, 2024, Building Simulation, DOI 10.1007/s12273-024-1208-4 (from URL) | Quantifying AC DR performance with rebound | not seen | Y | N | N | ? | ? | ? (influencing-factor analysis) | N | N |
| 15 | NRCan CanmetENERGY 2012-228, community DR, [PDF](https://ressources-naturelles.canada.ca/sites/www.nrcan.gc.ca/files/canmetenergy/files/pubs/2012-228.pdf) | Community DR implementation | rebound peak 20% above baseline | Y | N | N | N | Y | N | ? | N |
| 16 | Müller & Jansen, 2018, arXiv:1806.07670, DOI 10.48550/arXiv.1806.07670 | Field demo, >300 heat-pump buildings | 40–65% aggregate load reduction; rebound "can be damped" | Y | N | N | N | Y | N | N | N |
| 17 | Rigaux, Hamels, Ovaere, 2025, Energy Economics 148, DOI 10.1016/j.eneco.2025.108565 | Heat-pump flexibility field experiment (9 HPs, 287 events) | −250 W initially; net zero after 18 h; ~1 kWh/event; −0.38 °C; 19% overrides | Y | N (override) | N | Y (comfort) | Y | N | N | N |
| 18 | Crawley et al., 2023, BSERT, DOI 10.1177/01436244221145871 (from URL) | Three heat-pump DR control options, UK | recovery-period spike (no % seen) | Y | N | N | ? | Y | N | N | N |
| 19 | Hofmann & Lindberg, 2024, Energy Policy 184:113821, DOI 10.1016/j.enpol.2023.113821 | iFlex hourly-price RCT, 3,746 households | −2.92% in high-price hours; no significant decline over repeats; stronger above 15 NOK/kWh | N | Y (tested; null) | N | N | Y | N | N | N |
| 20 | Hofmann & Siebenbrunner, 2023, Data in Brief, DOI 10.1016/j.dib.2023.109571 | iFlex dataset | hourly data plus surveys | – | – | – | – | dataset | – | – | N |
| 21 | NESO, Household engagement with DFS 2022/23, [PDF](https://www.neso.energy/document/282981/download) | DFS evaluation | 4% took part in all or nearly all events | N | Y (participation over time) | N | N | Y | N | N | N |
| 22 | Octopus Energy, Saving Sessions analysis, [PDF](https://octoenergy-production-media.s3.amazonaws.com/documents/Octopus_Energy_Saving_Sessions_Analysis.pdf) | Supplier DFS analysis | participation constant at 57–71% | N | Y (null) | N | N | Y | N | N | N |
| 23 | Octopus–NG ESO Domestic Scarcity Reserve trial, 2022, [PDF](https://octoenergy-production-media.s3.amazonaws.com/documents/OE-NGESO_Domestic_Scarcity_Reserve_Trial_Results_vSEND_v2.pdf) | Turn-down trial | stabilising participation; per-kWh incentive better | N | Y | N | N | Y | N | N | N |
| 24 | Metcalfe et al., Nov 2023, J-PAL WP4776, [PDF](https://www.povertyactionlab.org/sites/default/files/research-paper/WP4776_Impact-of-demand-response-on-energy-and-welfare_Metcalfe-et-al_Nov2023.pdf) | DFS welfare and consumption impact | no penalty for non-response (numbers not seen) | ? | ? | N | ? (welfare) | Y | N | N | N |
| 25 | SMUD SmartPricing Options Final Evaluation, 2014, [DOE PDF](https://www.energy.gov/sites/prod/files/2017/08/f36/SMUD_SmartPricingOptionPilotEvaluationFinalCombo11_5_2014.pdf) | TOU/CPP pilot | ~25% CPP peak cut; +60% price gives ~+20% reduction | ? | ? | ? (demand model) | N | Y | N | N | N |
| 26 | BGE Smart Energy Pricing pilot, Summer 2008 evaluation (Apr 2009), [PDF](http://www.ambientdevices.com/images/pdf/BGESEPSummer2008Report-05_05_09.pdf) | Dynamic peak pricing pilot | 32.5% peak cut on critical days, 4.4% on non-critical days | ? | ? (persistence measured) | ? | N | Y | N | N | N |
| 27 | Faruqui & Sergici, Arcturus, 2013/14, [CPUC PDF](https://files.cpuc.ca.gov/gopher-data/energy_division/TVP/2014%20Arcturus_312442_1_En_4_Chapter_Online.pdf) | Meta-analysis, 34 pilots / 163 treatments | log-linear arc of price responsiveness | N | N | N | N | Y | N | N | N |
| 28 | Faruqui & Warner, Arcturus 2.0, 2017, [CPUC PDF](https://webproda.cpuc.ca.gov/-/media/cpuc-website/divisions/energy-division/documents/electric-rates/2017-electric-rate-forum/2017-arcturus-2-0-10122017.pdf) | 63 pilots / 337 treatments | lower response than 1.0 below a ratio of ~4 | N | N | N | N | Y | N | N | N |
| 29 | Kahn-Lang, Zhu, Palmer, Cappers, 2025, RFF WP 25-04, [PDF](https://media.rff.org/documents/WP_25-04_vSszGzz.pdf) | Meta-analysis, 140 analyses / 39 papers | 16% average peak reduction; argues uncertainty is under-reported | N | N | N | N | Y | Y (meta-uncertainty) | N | N |
| 30 | Irish CER smart-meter trial, 2011, [news](https://www.siliconrepublic.com/?p=459380); [ESRI WP508](https://www.esri.ie/system/files/publications/WP508.pdf) | ToU RCT | −8.8% peak, −2.5% total (residential) | N | N | N | N | Y | N | N | N |
| 31 | Low Carbon London dToU trial (UKPN), [Ofgem](https://www.ofgem.gov.uk/ofgem-publications/90886/2.lclinfluencingcustomerprofilesandnewinteractions.pdf) | Dynamic ToU trial | ~0.05 kW/household average reduction | N | N | N | N | Y | N | N | N |
| 32 | Polish zonal-tariff elasticity, 2019, Energies 12(22):4317, [IDEAS](https://ideas.repec.org/a/gam/jeners/v12y2019i22p4317-d286335.html) | Self/cross elasticities from load profiles | not seen | N | N | Y | N | Y | N | N | N |
| 33 | Nirmala, Jain, Gupta, IGIDR WP, [IGIDR](http://www.igidr.ac.in/igidr-publicationprice-responsiveness-household-electricity-demand-increasing-block-tariffs-evidence-india-nirmala-manisha-jain-disha-gupta/) | Residential price response under IBT | elasticity −0.12; inverted-U by income | N | N | N | N | Y | N | N | Y |
| 34 | "One price doesn't fit all", 2019, Energy Economics, PII S0140988319301720 | Heterogeneous residential elasticity, NSSO 2005–12 | average −0.39 | N | N | N | N | Y | N | N | Y |
| 35 | Income and price elasticities of Indian electricity demand, 2023, Electricity Journal, PII S1040619023000520 | Sectoral elasticities 1981–2020 | aggregate −0.66, residential −0.83, industrial −0.63 | N | N | N | N | Y | N | N | Y |
| 36 | Time-varying price elasticity, India 1975–2013, 2019, Energy, PII S0360544219311727 | Kalman-filter aggregate elasticity | −0.21 | N | N | N | N | Y | N | N | Y |
| 37 | Filippini & Pachauri, urban Indian household elasticities **[venue/year from memory]**, [ETH](https://www.research-collection.ethz.ch/server/api/core/bitstreams/cbe82e5b-8c8e-472c-ad48-4879f526eb0a/content) | ~30k urban households | price alone has limited effect | N | N | N | N | Y | N | N | Y |
| 38 | LBNL/TPDDL/Honeywell ADR project, [LBNL](https://emp.lbl.gov/publications/findings-advanced-demand-response) | C&I automated DR, Delhi | 167 buildings, >25 MW enrolled, ~10% potential peak curtailment | N | N | N | N | Y | N | N | Y |
| 39 | Scientific Reports 2024, microgrid DR with user satisfaction, [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11239861/) | Two-objective price/incentive DR | +9.51% satisfaction; +27.24% DR | ? | N | ? | Y | N | N | ? | N |
| 40 | Microgrid DR models review, RSER, DOI 10.1016/j.rser.2018.06.017 (from file name), [UTS](https://opus.lib.uts.edu.au/bitstream/10453/131376/4/10.1016j.rser.2018.06.017.pdf) | Review: elasticity/benefit DR, battery limits | – | ? | ? | Y | Y | N | ? | Y | N |
| 41 | Frontiers Energy Res. 2026, endowment-effect microgrid DR, [Frontiers](https://www.frontiersin.org/journals/energy-research/articles/10.3389/fenrg.2026.1884900/full) | Loss-aversion DR; explicitly excludes fatigue | not seen | ? | N | ? | ? | ? | ? | ? | N |

### Inferences
- The proposed paper has a clear novelty position. Its distinctive contribution would be combining (a) distributed or energy-conserving rebound, (b) fatigue with recovery, (c) an elasticity matrix and (d) a discomfort cost in one microgrid simulator with a battery, then ranking these behavioural inputs with variance-based GSA plus active subspaces. Evidence for this: no paper in the inventory has RB = FT = XE = Y together with GSA = Y, and the uncertainty methods found are IGDT, stochastic optimisation and MLE.
- Parameter ranges for the GSA should be stated as drawn from heterogeneous sources (Section 1–3 inferences). The iFlex null-fatigue result argues for a fatigue range that includes zero.

---

## Gaps (searched combinations not found, with confidence)

1. **Rebound + fatigue + cross-elasticity + GSA (Sobol / active subspaces) in a microgrid with battery.** Not found. Searches: "global sensitivity analysis Sobol demand response price elasticity uncertainty customer behaviour"; "\"response fatigue\" demand response aggregator model rebound elasticity uncertainty"; "microgrid demand response customer dissatisfaction cost quadratic benefit function load shifting rebound elasticity battery". **Confidence: medium-high** that no prominent paper does this. The searches were limited (no IEEE Xplore or Scopus query interface, ScienceDirect blocked), so a niche conference paper could exist.
2. **Active subspaces applied to DR or microgrid behavioural parameters.** Not specifically searched by name. The general GSA search returned nothing DR-specific. **Confidence: low-medium.** I recommend a dedicated search ("active subspace" + microgrid / demand response) before claiming novelty.
3. **Field-calibrated fatigue decay or recovery rates.** Not found. Every fatigue model seen uses assumed parameters or duration caps, while the iFlex and Octopus field evidence shows little fatigue. Searches: those in Section 2. **Confidence: medium.**
4. **Distribution of empirical rebound fractions across trials (meta-analysis).** Not found. Only single-trial figures: +20% new peak (NRCan), payback over 18–36 h (Rigaux 2025), "damped" (Müller & Jansen). Searches: "empirical rebound after demand response event measured percent smart meter field study households heat pump"; "rebound effect payback demand response new peak modelling distribution network thermostatically controlled loads". **Confidence: medium.**
5. **India: hourly or ToU self/cross elasticity, rebound, or fatigue estimates; open Indian DR datasets.** Not found. Indian elasticities (−0.12 to −0.83) are annual or block-tariff values. The TPDDL residential pilot results are unpublished as far as I found. Searches: "price elasticity electricity demand India time-of-use residential estimate"; "India demand response pilot Tata Power Delhi BESCOM residential results load reduction". **Confidence: medium-high** for openly available material.
6. **Empirical 24×24 cross-elasticity matrices from smart-meter data.** Only the Polish Energies 2019 study was found. Kirschen and Aalami values are assumed. **Confidence: medium.**
7. **Field-calibrated discomfort-cost coefficients.** Not found. Only proxy evidence: −0.38 °C and 19% override (Rigaux 2025). **Confidence: medium.**
8. **OG&E SmartHours persistence or fatigue results, and the BGE persistence section.** Not retrieved. **Confidence: low**; this is a search limitation, not evidence of absence.
9. **Unverified items to check before citing:** DOIs for Kirschen 2000 and the two Aalami 2010 papers; authors of the IGDT 2022, HEMS 7984899, heat-pump S0306261916315975, Energies 19(22):5549 and "One price doesn't fit all" papers; the "30–50% rebound peak, 141 buildings" and "74% reduction, no rebound" heat-pump claims; Samadi 2010 and Li–Chen–Low 2011 (from memory); Pecan Street access terms.
