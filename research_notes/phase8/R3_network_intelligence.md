# R3: "Our own network intelligence" for LunarHaul. State of the art and a recommended fleet-brain network

Date: 13 December 2026. Research only: nothing in `C:\Lunar Project` was changed.
Scope: a small neural model (<200k parameters, CPU-trainable in minutes, plain-JS inference) that coordinates the multi-owner
rover fleet, trained on the simulator's own data.

---

## 0. Bottom line

1. **The repo's own results set the bar, and it is a hard one.** At NASA's cadence, random allocation is as fast as the
   marketplace (E63/E64) because the fleet is idle more than 99 % of the year. The dispatch rule starts to matter only
   at about 128 times NASA's landings (E70). The existing learned bid (an MLP of about 1.5k parameters, trained by DAgger on
   an oracle) did **not** beat the hand rule (-0.25 h, CI -1.69 to +1.20 at 30 % load). The linear bid's gain
   (-2.32 h) came entirely from one slack weight, and a hand rule tuned with the same search budget matched it at 30 % load.
   So a dispatch network can only show a gain where there is headroom. **Step one has to be measuring that headroom
   with a hindsight or rollout oracle, before any network is built.**
2. **Literature verdict.** Attention and GNN allocators (Kool's AM, MatNet, CapAM, ScheduleNet/HetGAT, HM-MATAS) win mainly
   on *speed* and *scalability* against slow solvers or weak heuristics. On small instances, exact assignment and
   tuned heuristics are at par or better. The strongest small-fleet result is "learned incentive weights on top of bipartite
   matching" (Paul et al., ICRA 2024), which is **at par** with expert heuristics and more robust. Ride-hailing gains (DiDi
   CVNet, NeurADP) come from a **learned value of the post-decision state** fed into a *matching solver*, not from
   a network that replaces the solver. With small problems, plain ADP beats the neural version (Dehghan et al. 2023).
3. **Recommendation: "learn the cost, keep the solver".** A bipartite vehicle-by-item attention encoder of about 42k parameters
   (MatNet-lite), with multi-task heads:
   - a pair score (imitation of a rollout expert);
   - ETA quantiles;
   - three calibrated risk heads (night strand, link loss, ejecta closure);
   - a post-decision value head.

   Scores go into the existing Hungarian/marketplace machinery, behind the existing hard feasibility masks. A 4-member ensemble
   (about 170k parameters in total) gives the uncertainty. When the members disagree, the system **falls back to the marketplace**.
4. **What would be genuinely new:**
   - uncertainty-gated learned dispatch with a certified fallback;
   - multi-owner fairness and lunar-specific risks (night, Earth-link windows, ejecta closures) co-predicted and calibrated;
   - a pre-registered *load-ladder* evaluation that reports where learning helps and where it does not;
   - the same network auditable in a browser.

   None of the work found combines these (see section 8; the novelty searches were not exhaustive).

---

## 1. What already exists in the repo (learned components and their reported results)

| Component | Where | Architecture / size | Training | Reported result |
|---|---|---|---|---|
| **Wrong-position (integrity) detector**, E56 | `lunarsim/nn/` (`model.py`, `train.py`, `evaluate.py`, `baselines.py`, `landscape.py`); policy `data/policies/integrity_net_v1.json` | Causal dilated 1D TCN, kernel 3, dilations 1-32, 24 channels, residual; **9,529 params**; 127 s receptive field; 10 inputs at 1 Hz with fixed squash transforms (no fitted stats). torch + float64 numpy runtimes, JSON codec, browser check vectors (tol 1e-6) | Class-balanced BCE, Adam 3e-3 cosine, 16 epochs, CPU 5-9 min/run; pre-fixed search rule (5 runs), 5 final seeds | Test recall 0.90 at 1 false alarm per pair-day (realised 0.53), against logistic regression 0.86 (realised 1.26), CUSUM 0.77, chi-square 0.71. Beats the innovation tests on jumps and noise. **Not** better than logistic regression on jumps or at 1 alarm per pair-hour (0.94 vs 0.95). **Out of distribution, calibration collapses:** false alarms rise from 0.53 to 13.8 per pair-day, and small jumps and drifts go undetected (0.23 / 0.11). About 40 % of slow drifts are found by nobody (one range cannot see errors across the line of sight). H15: (a) held, (b) failed, (d) happened. |
| **Learned bid (C_LEARNED)**, B-74/B-122 | `lunarsim/atc/learned.py`, `tools/atc/train_bid.py`; `data/policies/atc_bid_v1.json`, `atc_bid_linear_v1.json` | g(features) correction to the auction bid: MLP 13-32-32-1 tanh (about 1.5k params) and a linear baseline; 13 local features (job_h, age, prio, mass_frac, approach_h, battery, dark_or_low, link_base, heard, queue, bundle_n, slack_d, landing) | DAgger on O_ORACLE (full-information pooled marketplace); train seeds 1000-1009, tune 2000-2004, eval 1-30 | `results/ATC_learned_eval_fixpoint.json`. At 30 % load: oracle 14.93 h, hand 14.09, MLP 13.85 (vs hand -0.25, CI -1.69..+1.20, **no difference**), **linear 11.77 (-2.32, CI -4.09..-0.55)**. At 60 %: linear -31.5 h vs hand. Held-out agreement with the teacher: hand 0.884, MLP 0.863, linear 0.707, so **the policy that agrees least with the teacher wins** (the teacher is myopic). CHANGELOG: the linear gain is the slack weight alone; a hand rule tuned with the same budget beat linear at 30 % load. |
| **Skyline network**, E69 | `tools/site_atlas/skyline_nn.py`; `data/site_atlas/skyline/` | MLP, 18 per-bearing features from a coarse int16 DEM, 2 hidden layers of 24 units, tanh, predicts the correction to the coarse skyline at 2 m and 2.5 m (residual learning) | 20k training points, 5 spatial folds, width chosen from 24/48/72 on validation only | Mean skyline error down **36.6 %** vs coarse terrain (all 5 folds; H24 supported); Sun+Earth share within 5 points at 98 % of held-out points (H25). At the 7 named places it is **no better** than coarse terrain (0.71° vs 0.66°; H26 predicted this). |
| Learned lander and rover policies (Phase 3) | `data/policies/lander_*`, `rover_bc_s0.json/.onnx` | BC / behavioural-cloning policies with check vectors | | (not central here) |

The dispatch mechanisms to compare against are in `lunarsim/dispatch.py`:
- `inhouse` (each owner alone, oldest first, nearest vehicle);
- `pooled_greedy`;
- `central_assign` (Hungarian on job hours minus 0.05 × age, one item per vehicle: the "batched assignment");
- `marketplace` (sequential single-item auction with bundling, team lift, backhaul, a night check, consolidation of bulk items and anticipatory staging; hooks `selector`, `bid_adjust`, `team_hook`);
- `random_allocation` in `tools/moonbase/rules.py` (the baseline of Baima et al. 2024; it has its own RNG stream).

**House conventions the new work must keep:**
- seeds are split train/tune/eval (1000+/2000+/1-30);
- common random numbers, with paired 95 % CIs;
- every hypothesis is pre-registered in `paper/atc/PREREG*.md`;
- policies are JSON (`lunarsim-policy`) with check vectors for the browser;
- no fitted normalisation statistics in the integrity net;
- each step resumable and under 9 minutes;
- the builds refuse numbers that do not come from a results file.

**Implication.** The project already knows the main failure modes of learning here:
- imitating a myopic oracle caps you at the oracle;
- a 1.5k MLP did not beat a tuned hand rule;
- a detector trained on one generator miscalibrates out of distribution;
- there is no headroom at NASA's cadence.

A bigger network will not fix any of these by itself. The design below targets each one.

---

## 2. State of the art by topic

### 2.1 Attention / GNN for multi-robot task allocation and dispatch

- **Attention Model (Kool, van Hoof, Welling, ICLR 2019).** A transformer encoder with a pointer decoder, trained with REINFORCE and
  a greedy rollout baseline. TSP gaps 0.32 % (n=20) and 1.71 % (n=50) for a single greedy construction, which is *worse* than
  exact or LKH solvers on these sizes; the gains are speed and generality. Generalisation degrades sharply off the
  training size. https://arxiv.org/abs/1803.08475 ; generalisation critique: https://arxiv.org/abs/2207.07212
- **POMO (Kwon et al., NeurIPS 2020).** Multiple-start rollouts and a shared baseline; the strongest of the AM family on
  routing. https://arxiv.org/abs/2010.16011
- **MatNet (Kwon et al., NeurIPS 2021).** An encoder for *bipartite* problems given as a cost matrix (two node sets, edge
  matrix in the attention). This is the closest architectural fit to vehicle-by-item assignment. Flexible flow shop makespan
  27.3/51.5/91.5 vs PSO 29.1/55.1/97.3. https://arxiv.org/abs/2106.11113 , code https://github.com/yd-kwon/MatNet
- **ScheduleNet / heterogeneous graph attention (Wang & Gombolay, RSS 2020)** for multi-robot scheduling with
  temporospatial constraints. https://core-robotics.gatech.edu/files/2021/07/AURO_RSS20_Preprint.pdf .
  **HM-MATAS** (heterogeneous graph transformer, simultaneous allocation and scheduling):
  https://openreview.net/forum?id=k1fbdnwjCH . **E2AN** (edge-enhanced HGAT, 2026): https://doi.org/10.3390/app16020904
- **CapAM (Paul, Ghassemi, Chowdhury 2022/RAS 2025).** Capsule attention for MRTA. Its claims are over a *pure attention model*
  and over online non-learning MRTA methods (more than 10 times faster decisions). https://arxiv.org/abs/2205.03321
- **Bigraph matching with a learned incentive (Paul, Maurer, Chowdhury, ICRA 2024).** A GNN learns the edge weights of a
  bipartite matching, and the result is **"at par"** with expert-heuristic weights, with better robustness. *This is the
  pattern we recommend, and it is honest about the size of the gain.* https://arxiv.org/abs/2403.07131
- **Learned bidding inside CBBA (Rodriguez, Tarawneh, Koenig et al., UR 2026).** PPO-trained neural bids (NAM, LSTM, Set
  Transformer) inside CBBA's auction/consensus, with rewards shaped by MILP-optimal solutions. The abstract claims
  improvement over classical CBBA; no numbers in the abstract. https://arxiv.org/abs/2605.21932 . GACA (grouping auction,
  2026) is compared only to CBBA: https://arxiv.org/abs/2608.15884
- **HIPPO-MAT** (GraphSAGE + MARL, decentralised): https://arxiv.org/abs/2503.07662 . MRTA review for mobile robot fleets
  (2025): https://arxiv.org/abs/2501.08726
- **Learning inside exact solvers (Gasse et al., NeurIPS 2019).** A GCN on the variable-constraint bipartite graph imitates
  strong branching by cross-entropy classification. It is the template for "imitate an expensive expert, keep the exact
  machinery". https://arxiv.org/abs/1906.01629

**Do they beat auctions or Hungarian on small fleets?** No convincing evidence. No head-to-head GNN vs CBBA vs Hungarian benchmark
on small fleets was found (searches returned only CBBA-only comparisons). For one-shot assignment of fewer than 20 vehicles to
fewer than 40 items, Hungarian is exact and takes microseconds. A network can only win by changing *what is optimised*
(future value, risk), not by optimising the myopic cost better. This matches the repo's own finding: agreement with the
myopic oracle is anti-correlated with outcome.

### 2.2 Learned value functions for anticipatory dispatch; offline RL and imitation

- **Post-decision-state ADP (Powell; Simão et al., Schneider National).** A value of the resource state after the decision,
  learned from forward simulation and used inside a math-programming assignment. It is in industrial use for truckload fleets.
  https://pubsonline.informs.org/doi/10.1287/trsc.1080.0238 ;
  tutorial https://pubsonline.informs.org/doi/pdf/10.1287/educ.1063.0027
- **DiDi CVNet (Tang et al., KDD 2019)** and the Interfaces/Wagner-prize system. A deep value network over spatiotemporal
  state, used as the edge weight (immediate reward + discounted V(dest) - V(origin)) in a bipartite matching, with
  Lipschitz regularisation for stability. Reported to win in online A/B tests. https://arxiv.org/abs/2106.04493 ;
  https://pubsonline.informs.org/doi/10.1287/inte.2020.1047
- **NeurADP (Shah, Lowalekar, Varakantham, AAAI 2020).** A per-vehicle neural value plus an ILP matching. It serves up to 16 % more
  requests than the baselines on NYC taxi data. https://arxiv.org/abs/1911.08842 . **Caveat:** Dehghan, Cevik & Bodur (2023) find
  plain ADP *beats* NeurADP in smaller settings. https://arxiv.org/abs/2305.12028
- **Imitation of an expert solver under uncertainty (2026).** Imitates a two-stage stochastic (anticipatory) expert, not a
  myopic one, for dynamic assignment. https://arxiv.org/html/2601.05383v2
- **DAgger (Ross, Gordon, Bagnell, AISTATS 2011)**, already used in the repo. https://arxiv.org/abs/1011.0686
- **Offline RL**: CQL https://arxiv.org/abs/2006.04779 and IQL https://arxiv.org/abs/2110.06169 , both usable on logged sim
  transitions. For a simulator we own, **on-policy rollouts with common random numbers are cheaper and less biased**. Offline RL
  matters only if real logs arrive.
- **Rollout / policy improvement (Bertsekas).** One-step lookahead over a base policy is guaranteed to be no worse than the base
  policy in expectation. It is the natural expert for us: base policy = marketplace, rollout over the top-k candidate
  assignments.

**Lesson for us.** Value learning helps when the future is *predictable but ignored by the myopic rule*. Here that means the
published landing schedule, the lunar night (deterministic ephemeris), Earth-link windows (a stored contact plan) and
ejecta closures. The repo's linear bid already shows that one "slack" feature of this kind carries the whole gain.

### 2.3 Fault and integrity detection without GNSS; anomaly detection in multi-agent telemetry

- **RAIM-NET** (recurrent network for RAIM, GNSS-based): https://www.mdpi.com/2072-4292/12/9/1503
- **Integrity with cellular signals of opportunity + IMU** (Kassas group). Classical RAIM-style FDE with protection levels, no GNSS
  (the closest GNSS-free analogue; not neural).
  https://people.engineering.osu.edu/sites/default/files/2023-05/Kassas_Autonomous_integrity_monitoring_for_vehicular_navigation_with_cellular_signals_of_opportunity_and_an_IMU.pdf
- **Visual navigation integrity review.** DNNs lack integrity guarantees for positioning and are better used as supporting
  models for FDE. https://d-nb.info/1264223420/34
- **ML-based FDE for GNSS pseudoranges (2025)**, which proposes spatio-temporal GNNs and transformers:
  https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11820576/
- **Telemanom (Hundman et al., KDD 2018, JPL).** LSTM forecast plus nonparametric dynamic thresholds on SMAP/MSL; P/R
  87.5 %/80.0 %. https://arxiv.org/abs/1802.04431 . **ESA anomaly benchmark (2024)** criticises its undocumented thresholding and
  small datasets: https://arxiv.org/abs/2406.17826
- **GDN (Deng & Hooi, AAAI 2021).** Learns a sensor-relation graph and flags deviations, with attention for explanation.
  https://arxiv.org/abs/2106.06947

**Lesson for us.** E56's two open problems:
- (a) a single range cannot see errors across the line of sight;
- (b) miscalibration out of distribution.

The literature points to (a) **multi-neighbour fusion**: a small graph-attention layer over all of A's neighbours' innovations, the
GDN idea applied to rovers. For (b), **online threshold recalibration or conformal monitoring** is needed, not a bigger detector.

### 2.4 Learned terrain cost and traversability; surrogates for ejecta and line of sight

- **Mars 2020 ENav learned path ranking (Ono et al.).** A U-Net predicts ACE safety outcomes from a heightmap to *rank* candidate
  paths. ACE still checks the chosen path. Complex-terrain success rose from 69.9 % to 78.8 %, with 31 % less path inefficiency
  (1,500 Monte Carlo runs). https://arxiv.org/abs/2011.06022 . The "learned ranker, exact checker" pattern is directly reusable for dispatch.
- **NNPP.** Yutu-2-style DEM traversability (slope, roughness, step) with a neural heuristic to speed up search.
  https://arxiv.org/abs/2308.04792 . Mars self-supervised costmap: https://arxiv.org/abs/2509.11082
- **Viewshed surrogates.** AI-accelerated total viewshed (Schwencke et al. 2025: more than 99 % accuracy, more than 90 % less computation)
  https://scitepress.org/Papers/2025/131684/131684.pdf ; deep surrogate models for visual connectivity
  https://arxiv.org/abs/1912.12616 . No dedicated lunar horizon or ejecta-shadow surrogate was found. The repo's E69 is already
  ahead of what the search found for lunar skylines.

**Lesson for us.** A "direct-path from pad" surrogate (P4's map) could replace ray casting in the browser. The same residual
trick as E69 applies: predict the correction to a cheap coarse computation.

### 2.5 Multi-task "fleet brain", uncertainty and calibration

- **Uber DeepETA.** The network predicts the *residual* to the routing engine's ETA. Features are tokens with no positional encoding,
  continuous features are bucketized, and self-attention gave the best result of 7 architectures.
  https://www.uber.com/blog/deepeta-how-uber-predicts-arrival-times/
- **Multi-task loss weighting by learned homoscedastic uncertainty (Kendall, Gal, Cipolla, CVPR 2018):**
  https://arxiv.org/abs/1705.07115
- **Deep ensembles (Lakshminarayanan et al., NeurIPS 2017):** https://arxiv.org/abs/1612.01474 . **MC dropout (Gal & Ghahramani
  2016):** https://arxiv.org/abs/1506.02142 . **Ovadia et al. 2019:** ensembles are the most robust under dataset shift.
  https://arxiv.org/abs/1906.02530 . Temperature scaling (Guo et al. 2017): https://arxiv.org/abs/1706.04599 ; apply it
  after ensemble averaging (Rahaman & Thiery): https://arxiv.org/abs/2007.08792
- **Conformal prediction** (distribution-free intervals; marginal coverage under exchangeability):
  https://arxiv.org/abs/2107.07511 ; with temporal dependence: https://arxiv.org/abs/2205.12940

### 2.6 Honest evaluation

- **Accorsi, Lodi, Vigo (ORL 2022).** Guidelines for testing ML approaches to vehicle routing: strong OR baselines, equal time
  budgets, standard instances. https://arxiv.org/abs/2109.13983
- **Agarwal et al. (NeurIPS 2021) "statistical precipice".** Use interval estimates, IQM, stratified bootstrap, probability of
  improvement and performance profiles. https://arxiv.org/abs/2108.13264
- **Henderson et al. (AAAI 2018) "Deep RL that matters"**: seeds and variance. https://arxiv.org/abs/1709.06560
- **"When does deep RL beat calibrated baselines?" (2026 preprint).** A tuned rule beat six DRL algorithms, and wins were traced to
  uncalibrated baselines, single seeds and unequal budgets. https://arxiv.org/abs/2605.26418 . Andrychowicz et al. 2021, on
  baselines that shrink gains when tuned: https://arxiv.org/abs/2006.05990
- **Space RL review (2026).** Report task performance, expected cost, per-run violations and action feasibility separately.
  https://arxiv.org/abs/2611.35999
- **Lunar-specific.** Learned work found is single- or few-rover path and task planning (e.g. multi-rover Rainbow DQN with 91.5 % success
  in 200 environments, https://www.mdpi.com/2226-4310/11/4/253 ; a CMDP lunar rover planner,
  https://www.sciencedirect.com/science/article/abs/pii/S0952197623014719). **No learned dispatcher for a multi-owner lunar
  logistics fleet was found.**

---

## 3. Recommended architecture: "FleetBrain-S" (about 42k params per member; 4-member ensemble about 170k)

### 3.1 Principle
Keep the repo's exact and hand-checked machinery as the actuator and the safety layer:
- feasibility (`_feasible_single`, `_night_ok`, `_comms_blocked`, P5 limits);
- the matching (Hungarian `min_cost_assignment` or the marketplace selector).

The network **only supplies scores, predictions and uncertainty**, which is the ENav / DiDi / Paul-2024 pattern. This makes
the network auditable, keeps the existing safety arguments valid, and gives a natural fallback.

### 3.2 Inputs (one dispatch call = one bipartite graph; all features local to state at `sim.t`)

**Vehicle tokens, V ≤ 16, about 16 features:**
- owner (one-hot ≤ 4, or a learned 4-dim embedding);
- capacity / max capacity;
- battery SOC;
- night_ops flag;
- hours to next dark at its location / 336;
- hours to battery-empty / 336;
- in-base-mesh flag;
- degree / 8;
- queue length / 5;
- location's hours-to-next-Earth-link-window and window length;
- busy flag;
- repositioning flag;
- distance to nearest pad / 10 km;
- hours to next landing at its site / 336;
- owner's backlog share.

**Item tokens, I ≤ 40 (MAX_POOL), about 14 features:**
- priority (one-hot 3);
- age / 24;
- slack to target / 24;
- mass / max capacity;
- cargo class one-hot (bulk / oversize / standard);
- origin-pad landing-soon flag;
- dest-site class;
- owner (embedding);
- needs-team flag;
- number of items on the same lane;
- hours to the dest's next dark period.

**Pair (edge) features, V×I, about 10:**
- approach_h;
- planned job_h (from `_plan_hours`; memoised already);
- job_h / slack;
- mass fit (mass / capacity);
- night margin = next_dark - (t + job_h), clipped;
- fraction of the job inside an Earth-link window;
- closure overlap h (route crosses an ejecta closure scheduled during the job);
- same-owner flag (the multi-owner signal);
- marketplace bid / urgency (the hand score as an input feature: residual learning, as in DeepETA and E69);
- feasible mask (not an input; used for masking).

Use fixed transforms (slog1p / lin, as in the integrity net), not fitted statistics, so the JS port is exact.

### 3.3 Network (d = 32, 4 heads)
1. Linear embeddings: vehicle 16→32, item 14→32, edge 10→8 (edge MLP producing one attention bias per head, 10→16→4).
2. **2 MatNet-style mixed-score cross-attention layers.**
   - vehicle tokens attend to items, and items attend to vehicles;
   - attention logits = QKᵀ/√d + edge bias;
   - each followed by an FFN 32→64→32, with residual connections and LayerNorm (RMSNorm is simpler in JS);
   - parameters: about (4·32·32 + 64·32·2)·2 per layer ≈ 16.5k, so about 33k for 2 layers.
3. Pair representation p_ij = MLP([h_v, h_i, e_ij]) (72→32), about 2.4k.
4. **Heads** (about 6k in total):
   - **score** s_ij (1 logit): the dispatch utility of assigning i to v now;
   - **ETA** of the job: 3 quantiles (q10, q50, q90) of realised job hours, predicted as a residual to `job_h`;
   - **risk** (3 sigmoid logits): P(job stranded by dark), P(link outage > X h during the job), P(job hits an ejecta closure or evacuation);
   - **value** (per vehicle, pooled from h_v plus a global token): the expected urgent-delay-hours accrued over the next H = 168 h if this
     vehicle is committed to i (the post-decision value; DiDi/Powell style);
   - **"hold" logit per vehicle** (the option of leaving it idle or staging it: anticipation).

Total ≈ 42k per member. **Ensemble of 4 independently seeded members ≈ 170k (<200k).**

Inference cost: 16×40 pairs, 2 layers of d=32. That is under 1 ms in numpy and a few ms in plain JS; trivial against the engine.

### 3.4 Decision rule (the "fleet brain" in the loop)
1. Mask infeasible pairs (the existing hard rules; never learned).
2. Cost c_ij = -(mean over ensemble of s_ij) + λ_r·(risk-weighted expected loss). Add a hold column per vehicle.
3. Solve with the existing `min_cost_assignment` (Hungarian with hold columns). Team lifts and bundling stay in the marketplace path:
   the network score replaces the bid via the existing `bid_adjust` / `selector` hooks, so the model is a drop-in `selector`.
4. **Uncertainty gate.** If the ensemble standard deviation of the chosen pair's score (or the epistemic spread of the risk) exceeds a
   threshold τ, set on tuning seeds, defer *that vehicle's* decision to the marketplace. Report the deferral rate.

### 3.5 Training data from the simulator (the expert is the crux)
Imitating the myopic O_ORACLE already failed (section 1). Use an **anticipatory expert**:

- **Rollout expert (preferred).** At a sample of dispatch calls, branch the simulation. For each of K ≈ 8 candidate joint
  assignments (from marketplace, Hungarian, pooled greedy, random, the marketplace with each pair swapped, and the "hold" variants),
  roll forward H = 168 h with the marketplace as base policy under the **same random stream** (CRN). Label = realised cost
  (urgent delay-hours + w·stranded kg + cost). This gives:
  - a listwise target over candidates (softmax over -cost/T);
  - per-pair credit (the pair present in the best candidate);
  - value-head targets (realised H-hour cost after the decision).

  This is Bertsekas rollout, which is guaranteed no worse than the marketplace in expectation, so the label quality is bounded below.
- **Requirement / risk.** The engine has no `clone()` (no deepcopy or snapshot found in `lunarsim/engine.py`). Branching needs either
  `copy.deepcopy(sim)` (check that the RNG streams and the heap copy) or deterministic replay from the seed to t with a forced action at t
  (runs are deterministic with CRN, so replay works but costs O(t)). Budget: if a simulated year runs in about 10-30 s, then 8 branches ×
  168 h ≈ 8 × 0.5-1.5 s per labelled state, so about 2-5k labelled states an hour on one core. Run in resumable chunks of 9 minutes,
  as house practice requires.
- **Auxiliary targets are free.** ETA, strand, link-loss and closure-hit labels come from every executed job in ordinary runs: tens of
  thousands of jobs per simulated year at E70 loads. These train the ETA and risk heads with no expert at all.
- **DAgger.** Iteration 0 rolls out the marketplace. Later iterations roll out the network policy, and the visited states are labelled
  by the rollout expert (as `learned.py` already does).
- **State distribution.** Train across load rungs m ∈ {16, 32, 64, 128, 256} (E70) and phases MB-2/MB-3. Hold out MB-1, m=1 and fleet
  sizes for the OOD tests. Oversample states with a queue (no queue means nothing to learn).

### 3.6 Loss
L = L_list + α·L_value + β·L_ETA + γ·L_risk, with α, β, γ either fixed or set by Kendall-Gal learned log-variances:
- **L_list**: listwise cross-entropy of candidate assignments (candidate score = Σ s_ij over its pairs + hold logits) against the
  rollout soft-target; plus pairwise BCE on "pair in the best candidate".
- **L_value**: Huber on the H-hour realised cost (standardised by a fixed constant, not fitted).
- **L_ETA**: pinball (quantile) loss on log job hours, as a residual to `job_h`.
- **L_risk**: BCE per risk head, class-weighted (rare events).

Training: Adam 3e-3 cosine, 20 epochs, batch 64 graphs, 4 seeds (the ensemble) on 2 CPU threads. Expect 3-8 min per member at about
50k graphs, in line with E56's 5-9 min.

### 3.7 Calibration and uncertainty
- **Risk heads:** temperature scaling *after* ensemble averaging, on tuning seeds. Report ECE and reliability diagrams on eval seeds.
- **ETA:** split-conformal adjustment of the q10/q90 band on tuning seeds (CQR). Report empirical coverage on eval seeds and on the OOD
  sets, where coverage is *expected* to drop; E56 shows why this must be reported.
- **Epistemic:** ensemble disagreement drives the fallback gate. Report the AUROC of disagreement for "the network's choice was worse
  than the marketplace's" on eval seeds; that is the gate's own test.

### 3.8 Browser
- Export as the `lunarsim-policy` JSON (kind `bipartite-attn`) with a check file (inputs → expected logits, tol 1e-6), exactly as
  `integrity_net_v1`.
- Plain-JS forward pass: about 150 lines (matmul, softmax, layernorm, ReLU), with a small JS Hungarian (O(n³), n ≤ 56).
- The demo page shows, for a frozen state:
  - the score matrix as a heatmap;
  - the risk bars with calibrated probabilities;
  - the ensemble spread;
  - which decisions were deferred to the marketplace.

---

## 4. Evaluation protocol (pre-register as PREREG8 before any run)

**0. Headroom gate (first, decisive).** On E70 rungs m ∈ {1, 16, 64, 128, 256}, 30 eval seeds, compare the marketplace to the
**rollout expert run as a policy** (an upper bound on what imitation can buy). If the expert's gain over the marketplace has a 95 % CI
that includes 0 at a rung, register that **no learned dispatcher can show a gain there**, and do not claim one. This is expected at m=1
(E63: the fleet is 99 % idle).

**1. Arms:**
- random;
- inhouse (each owner alone);
- pooled_greedy;
- central_assign (batched Hungarian);
- marketplace;
- marketplace + linear learned bid (the existing best learned);
- **a hand rule tuned with the same budget** (CHANGELOG precedent);
- FleetBrain-S (single member);
- FleetBrain-S ensemble with the gate;
- rollout expert (upper reference).

**2. Ablations** (each is a claim to test, not to assume):
- (a) pair-MLP on the same edge features, without attention. *Does attention matter?* At V ≤ 16 it may not.
- (b) no value head;
- (c) no risk heads;
- (d) no hand-score input feature;
- (e) imitating O_ORACLE (myopic) instead of the rollout expert;
- (f) no gate;
- (g) a linear model on the same features. *Is the network more than its best feature?*

**3. Seeds:**
- train 1000-1049;
- tune 2000-2009 (τ, temperatures, conformal, early stop, model choice);
- eval 1-30 (scored once);
- CRN across arms, paired differences.

**4. Metrics:**
- urgent delay (censored) mean and p90;
- stranded kg;
- cost per kg;
- backlog slope ("cannot keep up" as in E70);
- **per-owner urgent delay and the worst-owner gap** (multi-owner fairness);
- deferral rate;
- wall time per dispatch call;
- calibration: ECE, conformal coverage;
- headroom captured = (marketplace − FB)/(marketplace − expert).

**5. Statistics:**
- paired 95 % bootstrap CIs (stratified by rung);
- Holm correction across rungs;
- IQM and probability of improvement (Agarwal et al.);
- 5 training seeds of the whole pipeline, with between-seed SD reported.

**6. OOD sets:**
- MB-1 (never trained);
- m=1 and m=512;
- fleet ±50 %;
- a different owner count;
- Earth-link blackout doubled;
- night length +20 %;
- landing failure rate ×3;
- the Mars variant of P2.

Report both the frozen thresholds and the recalibrated ones, as E56 did.

**7. Safety:**
- strandings;
- reservation and keep-distance conflicts (where ATC is on);
- every infeasible-pair attempt; this must be 0 by construction, so assert it.

**8. Expected honest outcome** (state it in the pre-registration):
- no gain at NASA's cadence;
- a possible gain at m ≥ 64 from anticipation (night, link, landing);
- possibly no gain from attention over the pair-MLP.

---

## 5. Secondary networks worth building (same toolkit, same honesty)

1. **Integrity v2 (E56 follow-up).** Add a graph-attention layer over all of A's neighbours' 127 s TCN embeddings (GDN-style), to address
   cross-line-of-sight drifts. Add **online conformal / quantile threshold tracking** on fault-free running windows to address the
   OOD false-alarm blow-up (0.53 to 13.8 per pair-day). Baseline: the existing TCN plus multi-range least-squares RAIM.
2. **ETA / traversal-time surrogate** from DEM patches along the route (slope, roughness, sun angle), as a residual to `travel_h`.
   It feeds the FleetBrain ETA head.
3. **Direct-path (ejecta) surrogate.** A residual MLP over coarse-DEM features per (pad, cell), like E69, so the browser can redraw the
   P4 map for a user-placed pad. Validate against P4's ray-cast maps with spatial folds.

---

## 6. Build plan (each step resumable, under 9 minutes, per house rules)

1. **Branching.** Add `sim.fork()` (deepcopy plus an RNG-state check) or a deterministic replay helper. Test: fork, then the null action
   equals the un-forked run to the last digit.
2. **Headroom gate** (section 4.0). Stop here if there is no headroom at any rung.
3. **Feature extractor** (`lunarsim/nn/fleet_features.py`) with fixed transforms, plus a dataset builder with seed-split manifests and hashes.
4. **Baselines first:** a tuned hand rule, a linear model and a pair-MLP on the same features.
5. **FleetBrain-S** (torch + numpy reference + JSON codec + check vectors), a search rule fixed in advance (as E56), the ensemble and the gate.
6. **DAgger iterations 1-3.**
7. Evaluation (scored once), OOD, calibration, figures; then the JS port and the demo page.

---

## 7. Risks

- **No headroom.** Likely at NASA's cadence; the gate in section 4.0 makes this a reported result, not a failure.
- **Expert cost.** Rollout labels are expensive. Mitigation: label only states with a queue, K=8, and H=168 h; use the free auxiliary labels for the
  ETA and risk heads.
- **Distribution shift between DAgger iterations.** Aggregate the datasets, as `learned.py` does.
- **The attention layers may add nothing over the pair-MLP** at V ≤ 16. Report it if so; the multi-task heads and the gate are still useful.
- **Multi-owner incentives.** A central learned scorer ignores owners' strategic behaviour, so keep the marketplace's payment rules and
  report the fairness metric.

## 8. What would be genuinely novel (against the work found; searches were not exhaustive)

1. **An uncertainty-gated learned dispatcher with a certified fallback.** Published MRTA learners (CapAM, HetGAT/ScheduleNet, HM-MATAS,
   learned-CBBA) replace or augment the allocator but do not abstain to a verified mechanism when unsure, and they do not report the
   gate's own discrimination.
2. **A multi-owner lunar logistics setting** with deterministic-but-ignored structure (the night ephemeris, Earth-link contact plans,
   published landing schedules with ejecta closures) co-predicted as **calibrated risk heads** next to dispatch scores and ETA. No
   lunar multi-owner learned dispatcher was found; the lunar learned work found is 1-3-rover path and task planning.
3. **A rollout-expert imitation that is explicitly *not* the myopic oracle,** motivated by the repo's own negative result (agreement with
   the myopic teacher anti-correlates with outcome). Few papers report this failure of imitation openly.
4. **A pre-registered load-ladder evaluation with a headroom gate.** It reports *where* learned dispatch can matter (E70 rungs) and an
   upper bound from the expert, with equal-budget tuned hand rules, in line with Accorsi et al. and Agarwal et al. Most MRTA papers
   report only regimes where learning wins.
5. **Reproducibility.** A deterministic, browser-auditable JSON policy with check vectors, and per-owner fairness reported next to efficiency.

Not novel, so do not claim it: attention or GNNs for assignment (Kool, MatNet, HetGAT); learned values in matching (DiDi, Powell,
NeurADP); deep ensembles and conformal intervals; learned path ranking with an exact safety check (ENav).
