# Frozen protocol: compatible-state utility averaging

Date:15 December2026. This is a finite authored sensitivity diagnostic inspired by the January2015 working paper *Bike-Share Systems: Accessibility and Availability*. It is not the final2020 article, a reproduction of structural estimation, or evidence about actual Paris riders. Full working-paper text has been read; visual figures and aligned tables are still pending. Execution must wait for the recorded visual-source gate. Any amendment must precede outcomes and retain this first version.

## Question and primary comparison

How does conditioning neighboring utility shocks on the focal station's complete local state change expected station-choice error, compared with averaging shocks over states compatible only on the origin's choice set?

The primary outcome is the difference in mean absolute station-choice probability error, conditional-utility-mean minus compatible-utility-mean, averaged over every correlated-availability case with nonzero shock amplitude. Negative favors conditional weighting. Report the exact finite-census difference, individual gains/ties/losses and the range across layouts. These are deliberately authored configurations, not sampled cities or independent empirical datasets. Do not attach a population confidence interval, significance claim or generalization guarantee.

The conditional probability-mixture and dependency-limited evaluations are equality controls, not alternative fitted estimators. Their agreement follows from conditional expectation and known dependency sets; never present this identity as an empirical discovery or novel theorem.

## Frozen census

Twelve layouts × four availability distributions × four utility-shock amplitudes × two distance penalties =384cases. Evaluate all cases. No result-driven stopping, replacement, seed search or outcome filtering.

Eight stations start at a2×4grid, x=0,220,440,660m; y=0,220m. For layout ell=0..11, station j=0..7 receives x jitter5*((3*j+ell)%11-5) and y jitter5*((5*j+2*ell)%11-5)m. Twenty-one origins are the unjittered7×3grid x=0,110,...660m and y=0,110,220m, with equal origin mass. Each origin considers its nearest three stations within600m, ordered by distance then station index. These authored geometries are not actual station coordinates or commuter origins.

Station stock-in base probability is b_j/8, where b_j=3+(j+ell)%3. Evaluate all256binary states. State bits denote usable availability, not raw bike counts or the source's more-than-five-bike rule.

Four probability models, all with exact integer weights over denominator2*8^8:

- Independent: numerator twice the product of b_j for available bits and8-b_j otherwise.
- Common latent: equal mixture of independent products with numerators b_j+z, z=-1,+1.
- Opposed latent: same mixture, but add z*(-1)^j at station j.
- Strong common latent: same mixture with b_j+2z.

No clipping is required; numerators stay in1..7. These distributions model authored correlation, not an estimate of a real fleet. Exact weights must sum to their denominator. Use all states, including rare states; do not retain only the eight most frequent source states.

## Utilities and local dependencies

For origin i, N_i is its frozen nearby station set. The local set L_g for station g is the union of N_i over all origins considering g. For nonempty neighbor set A_g=L_g excluding g, define

h_g(S)=a * [sum over j in A_g of (-1)^(j+g)*(2*S_j-1)/|A_g| + (2*S_u-1)*(2*S_v-1)/4],

where u and v are the smallest and largest indices of A_g. With only one neighbor the product uses that index twice; with no neighbors h_g=0. Shock amplitudes a are0,0.25,0.75,1.5. These deterministic state-dependent shocks deliberately stress the aggregation assumption. They are not residuals fitted from data.

An available station's utility is c_g + beta*distance_in_km +0.3*b_g/8+h_g(S), where c_g=-0.2+0.1*((g+ell)%5), beta is-2 or-5. Constants are authored and not fitted/copy-calibrated source estimates. Outside utility is zero. Unavailable alternatives have probability zero. Use a stable multinomial logit including the outside option.

## Five evaluations

1. Direct: evaluate every full state and every origin, then average with exact state weights and equal origin masses.
2. Compatible utility mean: for target f and origin i that considers f, retain h_f exactly, but replace every other candidate g's shock by E[h_g(S) | S restricted to N_i]. Apply logit, then average. This is a source-inspired analogue of the working paper's compatible-neighbor-state utility averaging, not a claim to reproduce the entire source implementation.
3. Conditional utility mean: replace neighbor shocks by E[h_g(S) | S restricted to L_f], retain h_f exactly, apply logit, then average.
4. Conditional probability mixture: first compute direct probabilities, condition them on S restricted to L_f, then average across that state. This is an oracle-distribution control.
5. Dependency-limited cache: direct probabilities at origin i depend only on U_i, the union of L_g for g in N_i. Group states by S restricted to U_i, evaluate one representative per group, retain the sum of exact state weights. Assert the calculation equals direct. This does not establish lower runtime: the direct vectorized baseline may be cheaper.

Retain full-state and conditional group counts, full and approximated eight-station choice probabilities, origin-level probabilities, absolute errors, and total mass. Different target-specific approximation rows may fail to form one globally coherent probability model. Therefore record the sum of station probabilities and flag values outside[0,1]; do not silently normalize them or invent an outside-option estimate. The direct and exact-mixture controls must preserve unit mass including outside.

## Validation and comparison

Use double precision and a prospectively fixed absolute tolerance1e-10 for equality checks. Preserve exact integer availability weights, exact state ordering0..255, geometry definitions and all parameter labels. Absolute differences below1e-10 count as ties in finite-census gain/loss summaries. Save first outcomes before analysis or UI work. Any implementation failure is retained with traceback; corrections preserve failed artifacts and do not choose a new census.

An independently written checker must regenerate the geometry, nearby/local dependency sets, rational probabilities and all utilities without importing the runner. It must independently recalculate all384case station-level primary predictions and all equality controls, and check the full primary finite-census result. Use explicit scalar probability enumeration in the checker, rather than importing the vectorized evaluation implementation. Save the known inputs and a scientific seal. A fresh complete repeat is required after first validation; local exact byte equality is desired but cross-platform numerical differences must be diagnosed honestly.

Save detailed conditional group evidence for twelve cases selected before scoring by the lowest SHA256('compatible-state-v1|'+case_id) hashes. This is a fixed audit sample, not a set of best results. Do not inspect main outcomes until the complete run is terminal.

## Gates and limits

Before execution: immutable protocol commit; runner and independent-checker commits; recorded source/version and original294 identity clearance; native visual-source ledger marked complete for figures and aligned tables, or an explicit prospective amendment that narrows the claimed source reading while retaining the original gate. No such amendment is assumed.

No MPS, GPU, local-model or paid API work. Mert's existing inference/training process remains untouched. This CPU enumeration is not a field intervention or a fitted demand estimate. Public materials must retain working-version attribution, first results, equality controls, adverse outcomes and runtime limits. No sourcePDFs, private contact records or outreach are published or sent.
