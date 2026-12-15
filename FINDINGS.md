# Conditioning helps in this authored census; the effect is small

The frozen primary comparison favors conditional utility averaging in all 216 primary cases. Mean absolute station-choice error falls from 0.035598 percentage points for the normalized compatible-state approximation to 0.010395 points for conditional utility averaging: a reduction of 0.025202 points. This is an exact description of the authored census, not a confidence interval or an estimate of an effect in Paris.

## What was tested

The study enumerates 384 configurations: twelve jittered eight-station layouts, four exact joint availability distributions, four state-dependent shock amplitudes and two distance penalties. Each configuration includes 21 equally weighted authored origins and all 256 availability states. The 216 primary cases are the correlated-availability configurations with nonzero shocks. Geometry, distributions, amplitudes, comparisons and tolerances were committed before scoring. Protocol afdbce9 preceded implementation; amendment68ae399 added a secondary displayed-equation diagnostic before the first run. First complete outcomes f38dc4d were saved before analysis.

The source is Kabra, Belavina and Girotra's January 2015 INSEAD working paper 2015/08/TOM. Its text was read through the references; all seven figures and four aligned tables were then checked natively, along with the compatible-state equation on printed page 21. The later 2020 publisher PDF returned HTTP 403 and was not acquired or treated as read. The source's Paris observations, fitted residuals and estimation code are unavailable here.

## Findings and controls

- Primary conditional-minus-compatible error difference: −0.0002520249213392344 in probability units, or −0.02520249213392344percentage points. 216 lower-error cases, 0 ties and 0 higher-error cases at the frozen 1e-10 tie tolerance.
- Per-layout primary mean differences range from −0.043483 to −0.016545 percentage points. The layouts were authored, not sampled cities; there is no population significance claim.
- Across all 384 cases, compatible mean absolute error is 0.026607 percentage points and conditional error is 0.007838 points. These are secondary census summaries.
- Exact conditional probability mixtures and dependency-limited evaluation match direct enumeration; the largest station-level discrepancy across either control is 5.55e-17. This agreement follows from the known finite joint distribution and specified dependency sets. It is not a new statistical estimator or a discovered accuracy improvement.
- All 96 zero-shock cases pass the zero-error controls. Every method's origin/station values are independently checked. The scalar checker does not import the vectorized runner.
- The dependency-limited evaluator needs 64, 128 or 256 distinct state evaluations per origin, averaging 147.30 versus 256. Some origins retain the entire state space. This is a count of distinct evaluations, not a measured runtime speedup; vectorized direct evaluation may be faster.
- The secondary literal-equation score has mean absolute error 0.363206 percentage points across all cases. No authored case had aggregate station mass outside [0, 1]; no individual origin-averaged station score exceeded one. The absence of those flags in this census is not a general normalization guarantee.

## The equation distinction matters

Our normalized compatible arm keeps the focal shock fixed in both the numerator and denominator of its local logit. The displayed working-paper equation instead shows a focal-state shock in the numerator and a compatible-state average in all denominator terms. The prospectively added `literal_score` follows that displayed distinction for the authored shocks. It remains a secondary raw-score diagnostic, not a fitted model from the paper. It must not be called a probability distribution, normalized silently, or used to allege an error in the original empirical results. Fitted residual constraints and later source revisions were not reproduced.

## Why this is useful

A reviewer can distinguish the error caused by discarding dependence from the error caused by averaging utilities before a nonlinear choice calculation. Conditional weighting helps under these deliberately state-dependent shocks, but still differs from direct evaluation. Exact mixtures remove that approximation only because the complete authored distribution is known. Estimating that distribution from sparse real observations could introduce a different error; this experiment does not test it.

A practical companion should let the reader select a saved station system, compare approximations against direct enumeration, inspect the twelve prospectively selected conditional audits and export an assumption review. Its labels must keep hypothetical station geometry, known distributions, raw scores and source observations distinct. No application or website has been built yet.

## Reproduction status

The original run and independent scalar check completed. The checker regenerated all 384 configurations, 21 origins per configuration, 64,512 origin/station predictions per method across six methods, the twelve detailed conditional audits and the 216-case primary comparison. A fresh complete repeat and its independent checker have now finished; cases, summary, terminal manifest, audit selection and independent-validation receipt are all byte-identical. REPRODUCTION.json records their hashes. The thirteen-file scientific seal preserves the original protocol, prospective amendment, code, source-reading receipt and first outcomes. No GPU/model load or outreach was performed.
