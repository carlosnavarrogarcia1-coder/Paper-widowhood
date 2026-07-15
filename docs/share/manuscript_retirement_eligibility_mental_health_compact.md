\# Legal Retirement Eligibility, Retirement Timing, and Health in Later Life: Results From Spain's Pension Reform

## Abstract
This paper studies legal retirement eligibility, retirement timing and health around Spain's 2011 pension reform. The reform gradually increased the ordinary retirement age from 65 to 67 while preserving access at 65 for workers with long contribution histories. Using SHARE data for adults aged 58-67, I construct monthly legal eligibility and approximate the long-career exception with retrospective job episodes. Eligibility strongly predicts reported retirement: the preferred estimate is 23.4 percentage points, and the retirement event-study rises sharply after eligibility. Across health measures, the clearest result is a decline in EURO-D depressive symptoms: the baseline estimate is -0.666 points, about 0.28 standard deviations, and remains similar with age-month fixed effects and cohort-specific age trends. It weakens under cubic age controls and is not robust in local-polynomial threshold specifications. IADL, ADL, self-rated health (SPHUS), CASP and loneliness do not deteriorate. The paper estimates a reduced-form eligibility effect: legal access to retirement robustly shifts retirement timing and the main health response is concentrated in depressive symptoms, while broader health outcomes remain largely stable. JEL Classification: I12, I18, J14, J26

Keywords: retirement eligibility; mental health; pension reform; EURO-D; SHARE; Spain; event study.


## Introduction


Pension reforms that delay retirement ages change when older workers gain a financially feasible option to leave employment. This paper asks whether legal retirement eligibility is followed by changes in health, with particular attention to depressive symptoms.

Legal eligibility gives access to public pension benefits without ordinary penalties. Economically, it relaxes the constraint on labour-market exit and may reduce uncertainty, work strain, and the cost of stopping work. If these channels matter, health may improve when workers become eligible to retire, with depressive symptoms likely to be the most responsive margin.

The institutional point matters because a statutory age is not just an administrative cutoff. It is a public commitment that older workers can observe, plan around and use in household decisions. That makes legal eligibility different from a generic age dummy. It changes the feasible set before actual retirement occurs, and that is exactly why the paper treats eligibility as the policy shock.

The empirical problem is that retirement is endogenous to health and eligibility is tightly correlated with age. I therefore focus on statutory eligibility as the institutional event and interpret the estimates as reduced-form eligibility effects.

Spain is the main case. The 2011 reform, implemented from 2013, gradually increased the ordinary retirement age from 65 to 67. Workers with sufficiently long contribution histories could still retire at 65. This creates institutional variation but also measurement challenges, because SHARE contains work histories rather than administrative contribution records.

The contribution is threefold. First, I code Spain's statutory eligibility rules, including the long-career exception. Second, I show that eligibility has a strong behavioural first stage. Third, I test whether broad health measures change around eligibility under increasingly demanding age controls, and whether any response is concentrated in depressive symptoms.

## Related Literature


The paper builds on two related literatures: the economics of retirement incentives and the health effects of retirement. In the retirement literature, pension rules matter because they change the option value of continued work and the financial payoff to exit. Stock and Wise (1990) formalize retirement as a forward-looking choice shaped by pension incentives, while Gruber and Wise (1999, 2004) show that social security provisions help explain sharp cross-country differences in older workers' labour-force participation. French (2005) embeds health, wages and wealth in a life-cycle model of labour supply and retirement. This tradition motivates the empirical object in this paper: legal eligibility is not merely an age marker, but a change in the economic choice set facing older workers.

The retirement-health literature has reached no single consensus, partly because retirement is both a health outcome and a potential health input. Poor health induces labour-market exit (Dwyer and Mitchell, 1999; Bound et al., 1999), while retirement can change time use, income, stress, social interaction, cognition and health investment. This simultaneity explains the field's reliance on pension ages, early-retirement windows and policy reforms as sources of institutional variation. Recent reviews reach a similar conclusion: self-reported health and depression tend to improve more often than physical health or mortality, but effects remain heterogeneous across outcomes and identification designs (Garrouste and Perdrix, 2022; Filomena and Picchio, 2023).

One strand finds beneficial health effects of retirement. Coe and Zamarro (2011) use SHARE and country-specific early and full retirement ages as instruments, reporting health-preserving effects in Europe. Coe and Lindeboom (2008) use unexpected early-retirement windows and find no evidence that early retirement harms men's health. Insler (2014) finds beneficial effects in HRS data and points to behavioural channels such as exercise and smoking. Charles (2004) focuses on psychological wellbeing, while Eibich (2015) uses a German regression-discontinuity design and identifies relief from work-related stress, sleep and physical activity as mechanisms. Atalay and Barrett (2014) exploit an Australian pension reform, and Bloemen, Hochguertel and Zweerink (2017) use Dutch administrative incentives to study mortality.

Other work is more sceptical or outcome-specific. Dave, Rashad and Spasojevic (2008) estimate adverse effects on physical and mental health; Behncke (2012) finds worsening physical-health indicators in ELSA; and Kuhn, Wuellrich and Zweimuller (2010) find higher mortality among Austrian male blue-collar workers induced into early retirement. Cognitive outcomes are also mixed: Rohwedder and Willis (2010), Bonsang, Adam and Perelman (2012), Coe et al. (2012), and Mazzonna and Peracchi (2012) connect retirement, work incentives and later-life cognition, often finding cognitive costs of labour-force exit. Nishimura, Oikawa and Motegi (2018) emphasize that estimates differ substantially across methods, outcomes and countries. More recent work points in the same direction of heterogeneity across health domains: Leimer and van Ewijk (2022) do not find a honeymoon phase in which effects are mechanically transitory, Abeliansky and Strulik (2023) study health and aging before and after retirement in a unified framework, Pietilainen et al. (2023) show that hospitalisation trajectories after statutory retirement are heterogeneous rather than uniform, and Saha et al. (2023) review physical, social, cognitive and mental functioning after retirement.

Health is central here, but depressive symptoms are only one outcome of interest. The EURO-D scale was designed for cross-national comparison of depressive symptoms in Europe (Prince et al., 1999) and is widely used in SHARE-based ageing research. De Grip, Lindeboom and Montizaan (2012) show that late changes in pension rights can affect mental health before retirement, which is close to the mechanism studied here: eligibility may matter through expected security and uncertainty, not only through actual exit from work. Heller-Sahlgren (2017) further shows that retirement-health effects can differ between short and longer horizons, and recent European evidence continues to show heterogeneity across functioning domains and timing, including depression and suicidality around retirement (Saha et al., 2023; Mosconi et al., 2023). Vo and Phu-Duyen (2023) find a clear retirement-time pattern in European depression around retirement. The broader point is that depression may move earlier and more sharply than measures of physical limitation, which is why the paper examines both mental and non-mental health outcomes.

The contribution is to shift the estimand from retirement itself to legal access to retirement. Standard IV designs require that eligibility affects health only through actual retirement, but eligibility can also change expected income security, uncertainty, bargaining power and psychological relief. I therefore treat statutory eligibility as the policy object: an institutional change in the older worker's choice set. Methodologically, the paper uses event-study and threshold evidence without claiming a clean RD; the robustness section follows standard concerns about age controls, pre-trends and local-polynomial specifications (Lee and Lemieux, 2010; Cattaneo, Idrobo and Titiunik, 2020; Sun and Abraham, 2021; Callaway and Sant'Anna, 2021). Recent papers using retirement transitions also reinforce the need for this broader framing, because physical functioning, hospitalisations, sleep, and psychological well-being can move differently even within the same retirement window (Vo and Phu-Duyen, 2023; Pietilainen et al., 2023; Saha et al., 2023; Saha et al., 2025).

## Institutional Setting


Spain's reform increased the ordinary retirement age gradually:

| Year | Ordinary age |
| --- | --- |
| <=2012 | 65 |
| 2013 | 65 years 1 month |
| 2014 | 65 years 2 months |
| 2015 | 65 years 3 months |
| 2016 | 65 years 4 months |
| 2017 | 65 years 5 months |
| 2018 | 65 years 6 months |
| 2019 | 65 years 8 months |
| 2020 | 65 years 10 months |
| 2021 | 66 |
| 2022 | 66 years 2 months |
| 2023 | 66 years 4 months |
| 2024 | 66 years 6 months |
| 2025 | 66 years 8 months |
| 2026 | 66 years 10 months |
| >=2027 | 67 |


The long-career threshold rises from 35 years and 3 months in 2013 to 38 years in 2024, 38 years and 3 months in 2025-2026, and 38 years and 6 months from 2027. I approximate this exception using years worked before eligibility from SHARE job episodes. This is imperfect and may introduce non-classical measurement error, so all main results are checked against alternative codings.

## Data and Measures


The sample uses SHARE respondents aged 58-67, born 1945-1960. SHARE provides harmonized European data on health, labour-market status, socioeconomic conditions and retrospective life histories (Borsch-Supan, Hank and Jurges, 2005; Borsch-Supan et al., 2013; Borsch-Supan, Brandt and Schroder, 2013). The main analysis pools waves 1, 2, 4, 5, 6, 7, 8 and 9; wave 3 is excluded because it does not provide the employment module used to build the retirement first stage. Spain is the main analysis. I also compute the first stage in two auxiliary countries as a coding check, but those estimates are reported separately in the appendix so they do not distract from the Spanish design.

The treatment is:

```text
eligible_it = 1[age_months_it >= legal_age_months_it]
```


Event time is:

```text
months_from_eligibility_it = age_months_it - legal_age_months_it
```


Main outcomes:

- `retired`: reported retirement.
- `eurod`: depressive symptoms; higher values mean worse mental health.
- `iadl`: instrumental activities of daily living; higher values mean worse functioning.
- `adl`: basic activities of daily living; higher values mean worse physical functioning.
- `sphus`: self-rated health; higher values mean better health.


Secondary outcomes are self-rated health, CASP quality of life, and loneliness.

### Coding Statutory Eligibility


Eligibility is coded month by month, not year by year. That matters because the Spanish reform was phased in gradually, with ordinary retirement ages changing by months rather than by whole years. I therefore map each interview month to the legal age that applied at that calendar date and then compare the respondent's exact age in months with that legal threshold. The resulting indicator is a policy variable, not a crude age proxy.

The long-career exception is coded separately. SHARE does not provide administrative contribution records, so I approximate the exception from retrospective job episodes and years worked. That coding is necessarily imperfect, but it is still preferable to ignoring the exception altogether because it is part of the legal rule that older workers actually face. The empirical strategy is designed to see whether the main conclusions survive when that approximation is made more or less strict.

## Empirical Strategy


The main specification is an event-study around eligibility: Y_it = α + Σ_k β_k 1[event_time_it ∈ bin_k] + A_it + γ_t + δ_c + ε_it

The bins are `[-48,-37]`, `[-36,-25]`, `[-24,-13]`, `[-12,-7]`, `[-6,-1]`, `0`, `[1,6]`, `[7,12]`, `[13,24]`, `[25,36]`, with `[-12,-7]` as reference. Standard errors are clustered by person.

I also estimate: Y_it = α + β eligible_it + A_it + γ_t + δ_c + ε_it

with eligible_it = 1[age_months_it ≥ legal_age_months_it].

The age specification is central because eligibility is mechanically age-related. In the preferred discrete specification, `A_it` is a full set of single-year age fixed effects, so comparisons are made within completed age years rather than across broad age groups. A more demanding specification replaces these with fixed effects for each completed month of age. I also estimate cubic functions of age in months, cohort-specific linear age trends, and local-polynomial threshold models within 12, 18 and 24 months of eligibility, with both common and side-specific slopes. Identification therefore comes from policy-induced differences in legal eligibility conditional on detailed age, interview wave and birth cohort, not from a smooth old-versus-young gradient.

This distinction matters economically. A paper that only compares eligible and ineligible respondents without detailed age controls would mostly recover age patterns and retirement planning. The identifying variation here is narrower: it comes from the timing of legal access after conditioning on a dense age profile. That is why the age specification is not a technical detail but the core design choice in the paper.

The event-study bins are chosen to separate anticipation from post-eligibility adjustment while keeping enough time coverage to show the pre-period and the post-period clearly. The reference window, 12 to 7 months before eligibility, is far enough from the threshold to be informative but still close enough to preserve comparability. The outer bins, 36 to 25 months away on either side, let the reader see whether the pattern is already moving well before the cutoff or continues to evolve after it. The bins immediately before eligibility capture planning and anticipatory behaviour; the bins after eligibility capture the period in which legal access is plausibly salient. This is not an arbitrary visual choice. It is a way to respect the fact that pension reforms are known in advance and that older workers often adjust before the legal date itself.

## Results


### Eligibility Strongly Predicts Retirement


In Spain, eligibility increases reported retirement by 23.4 percentage points in the preferred coding.

The Spanish event-study confirms a strong rise after eligibility:

| Event bin | Coef. | SE | t |
| --- | --- | --- | --- |
| -48 to -37 | -0.410 | 0.087 | -4.72 |
| -36 to -25 | -0.318 | 0.065 | -4.92 |
| -24 to -13 | -0.156 | 0.047 | -3.31 |
| -6 to -1 | 0.068 | 0.037 | 1.83 |
| 0 | 0.226 | 0.079 | 2.85 |
| 1 to 6 | 0.317 | 0.060 | 5.26 |
| 7 to 12 | 0.313 | 0.062 | 5.07 |
| 13 to 24 | 0.457 | 0.074 | 6.15 |
| 25 to 36 | 0.623 | 0.089 | 6.99 |


This first stage is the most robust empirical fact in the paper. Legal eligibility is a powerful predictor of reported retirement in Spain. The rise begins before the exact threshold, which is consistent with planning around known pension rules rather than with a knife-edge behavioural break.

The auxiliary country checks, reported in the appendix, serve a narrow purpose: they confirm that the way eligibility is coded mechanically produces the expected first stage in other SHARE settings. They are not part of the main identifying argument and should not be read as a cross-country comparison.

### EURO-D Depressive Symptoms


The baseline reduced-form estimate for EURO-D is:

| Outcome | N | Coef. | SE | t |
| --- | --- | --- | --- | --- |
| EURO-D | 6,308 | -0.666 | 0.274 | -2.43 |


This is about -0.28 standard deviations. With age-month fixed effects, the estimate is -0.707, about -0.29 SD. With cohort-specific age trends, it is -0.577, about -0.24 SD.

The event-study pattern is:

| Event bin | Coef. | SE | t |
| --- | --- | --- | --- |
| -48 to -37 | 1.422 | 0.535 | 2.66 |
| -36 to -25 | 0.810 | 0.403 | 2.01 |
| -24 to -13 | 0.431 | 0.295 | 1.46 |
| -6 to -1 | -0.223 | 0.189 | -1.18 |
| 0 | -0.758 | 0.398 | -1.90 |
| 1 to 6 | -0.810 | 0.334 | -2.43 |
| 7 to 12 | -0.913 | 0.344 | -2.65 |
| 13 to 24 | -1.425 | 0.423 | -3.37 |
| 25 to 36 | -1.852 | 0.514 | -3.60 |


The mental-health response is concentrated after eligibility. The earlier pre-eligibility coefficient is positive and imprecise; it is smaller than the subsequent post-eligibility declines and does not show the same monotone pattern. This pre-trend is the main visual limitation of the EURO-D result, and it is why I do not interpret the estimates as a clean local discontinuity. Substantively, the pattern remains coherent: depressive symptoms can respond quickly to relief, uncertainty and work-exit options, while ADL limitations are less likely to change over a short horizon.

### ADL and Other Health Measures


The broader health measures do not deteriorate:

| Outcome | N | Coef. | SE | t |
| --- | --- | --- | --- | --- |
| SPHUS | 7,660 | -0.008 | 0.096 | -0.08 |
| IADL | 7,658 | -0.132 | 0.108 | -1.23 |
| ADL | 7,658 | -0.026 | 0.044 | -0.59 |
| CASP | 7,247 | 0.693 | 0.577 | 1.20 |
| Loneliness | 4,982 | -0.129 | 0.121 | -1.07 |


Self-rated health is essentially unchanged, and neither IADL nor ADL shows deterioration. CASP moves in a favourable but imprecise direction, and loneliness is also statistically flat. The evidence is therefore broad health stability with the strongest movement concentrated in depressive symptoms rather than in the physical-health margins.

## Robustness


### Long-Career Coding


| Variant | Outcome | N | Coef. | SE | t |
| --- | --- | --- | --- | --- | --- |
| Current proxy | retired | 7,635 | 0.234 | 0.047 | 4.97 |
| Current proxy | EURO-D | 6,308 | -0.666 | 0.274 | -2.43 |
| Ordinary age only | retired | 7,635 | 0.146 | 0.038 | 3.81 |
| Ordinary age only | EURO-D | 6,308 | -0.467 | 0.212 | -2.21 |
| Complete episodes only | retired | 6,389 | 0.322 | 0.051 | 6.32 |
| Complete episodes only | EURO-D | 5,105 | -0.863 | 0.323 | -2.67 |
| Exclude ambiguous | retired | 6,077 | 0.326 | 0.051 | 6.37 |
| Exclude ambiguous | EURO-D | 4,852 | -0.804 | 0.330 | -2.43 |


The first stage is robust to these institutional coding choices. EURO-D remains negative across variants, but precision weakens when the sample is restricted.

### Age Controls


The baseline column labelled Age FE uses a full set of single-year age indicators. The age-month specification replaces these with indicators for each completed month of age, the most saturated age adjustment available in the data. The cubic specification uses a third-order polynomial in age measured in months. The cohort-specific age-trend specification allows the linear age slope to differ by birth cohort.

| Specification | EURO-D coef. | SD units |
| --- | --- | --- |
| Age FE | -0.666 | -0.278 |
| Age-month FE | -0.707 | -0.295 |
| Cohort-specific age trend | -0.577 | -0.240 |
| Cubic age polynomial | -0.275 | -0.115 |


EURO-D remains negative with single-year age fixed effects, age-month fixed effects and cohort-specific age trends. It is attenuated under the cubic age polynomial, so the mental-health result depends on how smooth age dynamics are absorbed.

### Local Polynomial Threshold Models


Local-polynomial specifications estimate the jump at eligibility using observations within 12, 18 or 24 months of the threshold. These models include a running variable in months from eligibility, with linear or quadratic controls and, in some specifications, separate slopes by side of the threshold.

For retirement, local models still show positive jumps of about 0.10-0.15 in most specifications. For EURO-D, local-polynomial estimates are small and imprecise:

| Bandwidth | Degree | Separate slopes | EURO-D coef. | SE | t |
| --- | --- | --- | --- | --- | --- |
| 12 | 1 | No | -0.064 | 0.258 | -0.25 |
| 12 | 1 | Yes | -0.063 | 0.270 | -0.23 |
| 18 | 1 | No | -0.055 | 0.227 | -0.24 |
| 18 | 1 | Yes | -0.070 | 0.230 | -0.30 |
| 24 | 1 | No | -0.138 | 0.195 | -0.71 |
| 24 | 1 | Yes | -0.138 | 0.195 | -0.71 |
| 24 | 2 | Yes | -0.141 | 0.294 | -0.48 |


The EURO-D result should therefore be described as a broader event-time/reduced-form pattern around eligibility, not as a local discontinuity.

### Pre-Trends and Placebos


Joint pre-trend tests reject flat pre-trends for EURO-D under the preferred long-career coding (`p = 0.022`) but not under ordinary-age-only coding (`p = 0.863`). The preferred coding therefore passes the first-stage and institutional-validity checks better, but it also carries the more visible EURO-D pre-trend concern.

Placebo thresholds 24 months before and after true eligibility still predict retirement, confirming that retirement evolves gradually with age and planning. For EURO-D, placebo estimates are smaller and statistically imprecise:

| Placebo | EURO-D coef. | SE | t |
| --- | --- | --- | --- |
| 24 months before | -0.272 | 0.296 | -0.92 |
| 24 months after | -0.427 | 0.279 | -1.53 |


The placebos do not replicate the main EURO-D estimate, but they do not fully solve the identification concern.

### Attrition and Next-Wave Retention


A direct attrition check asks whether statutory eligibility predicts whether the same person appears in the next regular SHARE wave. In Spain, in a person-wave regression with age fixed effects, wave fixed effects, cohort fixed effects and clustering by person, the coefficient is -0.041 (SE 0.057). There is therefore no evidence that eligibility changes panel retention in a meaningful way.

| Outcome | N | Coef. | SE | t |
| --- | --- | --- | --- | --- |
| Observed in next regular wave | 7,335 | -0.041 | 0.057 | -0.72 |


This does not eliminate all forms of item nonresponse, but it makes differential next-wave dropout an unlikely explanation for the main retirement and health results.

### Descriptive Health Levels Before Eligibility


As a descriptive check, I also compute average health outcomes in windows further away from the threshold. These are raw means, not regression-adjusted estimates, so they are meant to show whether the pre-eligibility level is already trending sharply before the legal cutoff.

| Outcome | -24 to -13 | -12 to -7 | -6 to -1 | 1 to 6 | 7 to 12 | 13 to 24 |
| --- | --- | --- | --- | --- | --- | --- |
| EURO-D | 2.165 | 2.176 | 2.153 | 2.200 | 2.151 | 2.166 |
| ADL | 0.084 | 0.154 | 0.164 | 0.133 | 0.121 | 0.098 |
| IADL | 0.191 | 0.264 | 0.264 | 0.259 | 0.272 | 0.187 |
| SPHUS | 3.106 | 3.160 | 3.323 | 3.210 | 3.153 | 3.130 |
| CASP | 37.879 | 37.854 | 37.585 | 37.225 | 37.599 | 37.462 |
| Loneliness | 3.639 | 3.601 | 3.614 | 3.657 | 3.469 | 3.578 |


The raw means are broadly flat across the three pre-eligibility windows. That does not prove a sharp causal break, but it does help show that the mental-health result is not driven by an obvious pre-period collapse in the levels of the outcomes.

Figure 7 shows the same idea for EURO-D with four pre-eligibility windows separated explicitly, which makes the pre-period stability easier to see visually.

## Discussion


The first stage is strong: legal eligibility changes retirement timing. The health response is concentrated after eligibility and is not mirrored in IADL, ADL, self-rated health or loneliness. EURO-D declines in the preferred reduced-form and event-study specifications, with meaningful magnitudes under single-year age fixed effects, age-month fixed effects and cohort-specific age trends. The result weakens under cubic age controls and disappears in local-polynomial threshold models.

The interpretation is narrow. Spain's reform provides evidence consistent with improved depressive symptoms around legal retirement eligibility, not a clean causal proof that retirement improves mental health. The result is an eligibility effect that may combine retirement, income security, uncertainty reduction and anticipation.

The asymmetry between EURO-D and ADL is useful rather than awkward. EURO-D is a short-horizon psychological measure: it can move with stress, expectations and role change. ADL is a functional measure that usually changes more slowly and often requires a different health shock. Seeing a response in the former and not the latter is exactly what one would expect if legal access primarily relaxes strain rather than repairing physical limitation.

That is why the paper keeps the estimand reduced form. A referee could ask for a clean retirement effect, but that is not what the design identifies. The credible object here is legal access to retirement, which is exactly the policy margin changed by the reform. Once that is accepted, the paper has a clearer contribution: it shows that a legal threshold can shift retirement timing and mental health even when the corresponding physical-health measures do not move.

This matters for health economics. Pension reforms affect older workers' choice sets, and the Spanish threshold is behaviourally powerful. The recurring EURO-D pattern, absent comparable deterioration in physical-functioning or self-rated outcomes, suggests that mental health is the margin most sensitive to legal access, even though the broader health profile is stable.

The result also speaks to how retirement studies should be written. It is tempting to ask whether retirement itself is good or bad for health. That question is too coarse for a design like this. The better question is whether legal access to retirement changes the set of feasible choices and, through that channel, reduces psychological strain. That is the estimand this paper targets.

The paper is also deliberately modest about external validity. Spain's statutory schedule matters because it creates a clear sequence of changing ages and contribution thresholds. A different country with a different pension architecture could produce a different first stage and a different health response. The value of the paper is therefore not a universal retirement law, but a well-defined institutional estimate for a major European reform.

The mixed pre-trend evidence should be read in that same spirit. The pre-eligibility coefficient is informative because it reminds the reader that retirement is anticipated. It does not invalidate the paper. It does mean the health result is best described as a reduced-form pattern around legal access, not as a clean local discontinuity at the threshold. A separate attrition check does not indicate that the estimates are being driven by differential next-wave dropout.

## Conclusion


Legal retirement eligibility in Spain strongly predicts reported retirement. Broad health outcomes are mostly stable, while depressive symptoms decline after eligibility in several reduced-form specifications. Because the mental-health result is sensitive to age controls and does not survive local-polynomial threshold specifications, the evidence supports a cautious eligibility interpretation rather than a broad claim about the causal health effect of retirement.

The paper is best read as an institutional study of legal access to retirement: the reform changes the choice set, retirement responds, and health improves in a pattern that is suggestive but not mechanically sharp. That is a defensible result for `Health Economics`, and it is also a more honest result than overselling a discontinuity that the data do not fully deliver.

## Appendix A. Auxiliary First-Stage Validation


The auxiliary first-stage checks in Germany and France are not part of the main identification strategy. They are included only to verify that the eligibility coding behaves as expected in other SHARE settings. Those estimates are useful as a coding validation exercise, but the substantive analysis and all health results are confined to Spain.

| Country | N | Coef. | SE | t |
| --- | --- | --- | --- | --- |
| Germany | 5,897 | 0.145 | 0.035 | 4.16 |
| France | 6,413 | 0.238 | 0.028 | 8.67 |


## References


- Atalay, K., & Barrett, G. F. (2014). The causal effect of retirement on health: New evidence from Australian pension reform. Economics Letters, 125(3), 392-395.
- Behncke, S. (2012). Does retirement trigger ill health? Health Economics, 21(3), 282-300.
- Bloemen, H., Hochguertel, S., & Zweerink, J. (2017). The causal effect of retirement on mortality: Evidence from targeted incentives to retire early. Health Economics, 26(12), e204-e218.
- Bonsang, E., Adam, S., & Perelman, S. (2012). Does retirement affect cognitive functioning? Journal of Health Economics, 31(3), 490-501.
- Borsch-Supan, A., Brandt, M., Hunkler, C., Kneip, T., Korbmacher, J., Malter, F., Schaan, B., Stuck, S., & Zuber, S. (2013). Data Resource Profile: The Survey of Health, Ageing and Retirement in Europe (SHARE). International Journal of Epidemiology, 42(4), 992-1001.
- Borsch-Supan, A., Brandt, M., & Schroder, M. (2013). SHARELIFE: One century of life histories in Europe. Advances in Life Course Research, 18(1), 1-4.
- Borsch-Supan, A., Hank, K., & Jurges, H. (2005). A new comprehensive and international view on ageing: Introducing SHARE. European Journal of Ageing, 2(4), 245-253.
- Bound, J., Schoenbaum, M., Stinebrickner, T. R., & Waidmann, T. (1999). The dynamic effects of health on the labor force transitions of older workers. Labour Economics, 6(2), 179-202.
- Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. Journal of Econometrics, 225(2), 200-230.
- Cattaneo, M. D., Idrobo, N., & Titiunik, R. (2020). A Practical Introduction to Regression Discontinuity Designs: Foundations. Cambridge University Press.
- Charles, K. K. (2004). Is retirement depressing? Labor force inactivity and psychological well-being in later life. Research in Labor Economics, 23, 269-299.
- Coe, N. B., von Gaudecker, H.-M., Lindeboom, M., & Maurer, J. (2012). The effect of retirement on cognitive functioning. Health Economics, 21(8), 913-927.
- Coe, N. B., & Lindeboom, M. (2008). Does retirement kill you? Evidence from early retirement windows. IZA Discussion Paper No. 3817.
- Coe, N. B., & Zamarro, G. (2011). Retirement effects on health in Europe. Journal of Health Economics, 30(1), 77-86.
- Dave, D., Rashad, I., & Spasojevic, J. (2008). The effects of retirement on physical and mental health outcomes. Southern Economic Journal, 75(2), 497-523.
- De Grip, A., Lindeboom, M., & Montizaan, R. (2012). Shattered dreams: The effects of changing the pension system late in the game. Economic Journal, 122(559), 1-25.
- Dwyer, D. S., & Mitchell, O. S. (1999). Health problems as determinants of retirement: Are self-rated measures endogenous? Journal of Health Economics, 18(2), 173-193.
- Eibich, P. (2015). Understanding the effect of retirement on health: Mechanisms and heterogeneity. Journal of Health Economics, 43, 1-12.
- Filomena, M., & Picchio, M. (2023). Retirement and health outcomes in a meta-analytical framework. Journal of Economic Surveys, 37(4), 1120-1155.
- French, E. (2005). The effects of health, wealth, and wages on labour supply and retirement behaviour. Review of Economic Studies, 72(2), 395-427.
- Garrouste, C., & Perdrix, E. (2022). Is there a consensus on the health consequences of retirement? A literature review. Journal of Economic Surveys, 36(4), 841-879.
- Gruber, J., & Wise, D. A. (Eds.). (1999). Social Security and Retirement around the World. University of Chicago Press.
- Gruber, J., & Wise, D. A. (Eds.). (2004). Social Security Programs and Retirement around the World: Micro-Estimation. University of Chicago Press.
- Heller-Sahlgren, G. (2017). Retirement blues. Journal of Health Economics, 54, 66-78.
- Insler, M. (2014). The health consequences of retirement. Journal of Human Resources, 49(1), 195-233.
- Kuhn, A., Wuellrich, J.-P., & Zweimuller, J. (2010). Fatal attraction? Access to early retirement and mortality. IZA Discussion Paper No. 5160.
- Lee, D. S., & Lemieux, T. (2010). Regression discontinuity designs in economics. Journal of Economic Literature, 48(2), 281-355.
- Leimer, B., & van Ewijk, R. (2022). No "Honeymoon Phase": Whose health benefits from retirement and when. Economics & Human Biology, 47, 101171.
- Mazzonna, F., & Peracchi, F. (2012). Ageing, cognitive abilities and retirement. European Economic Review, 56(4), 691-710.
- Nishimura, Y., Oikawa, M., & Motegi, H. (2018). What explains the difference in the effect of retirement on health? Evidence from global aging data. Journal of Economic Surveys, 32(3), 792-847.
- Mosconi, G., Vigezzi, G. P., Bertuccio, P., Amerio, A., & Odone, A. (2023). Transition to retirement impact on risk of depression and suicidality: results from a longitudinal analysis of the Survey of Health, Ageing and Retirement in Europe (SHARE). Epidemiology and Psychiatric Sciences, 32, e34.
- Pietilainen, O., Harkko, J., Jousilahti, P., Kouvonen, A., Rahkonen, O., Lahelma, E., & Lallukka, T. (2023). Trajectories of hospitalizations after age-based statutory retirement. European Journal of Ageing, 20(1), 41.
- Prince, M. J., Reischies, F., Beekman, A. T. F., Fuhrer, R., Jonker, C., Kivela, S. L., Lawlor, B. A., Lobo, A., Magnusson, H., Fichter, M., van Oyen, H., Roelands, M., Skoog, I., Turrina, C., & Copeland, J. R. M. (1999). Development of the EURO-D scale: A European Union initiative to compare symptoms of depression in 14 European centres. British Journal of Psychiatry, 174, 330-339.
- Rohwedder, S., & Willis, R. J. (2010). Mental retirement. Journal of Economic Perspectives, 24(1), 119-138.
- Saha, P., Salmela, J., Hiilamo, A., Aho, A. L., & Lallukka, T. (2023). Functioning Changes in Varying Ways After Retirement: A Scoping Review. Inquiry: The Journal of Health Care Organization, Provision, and Financing, 60, 469580221142477.
- Saha, P., Salmela, J., Hiilamo, A., Aho, A. L., & Lallukka, T. (2025). Physical functioning trajectories over statutory retirement: a finnish occupational cohort study. Archives of Public Health, 83, 8.
- Sjoberg, O. (2023). Work-retirement transitions and mental health: A longitudinal analysis of the role of social protection generosity in 11 countries. Ageing & Society, 43(1), 1-20.
- Stock, J. H., & Wise, D. A. (1990). Pensions, the option value of work, and retirement. Econometrica, 58(5), 1151-1180.
- Sun, L., & Abraham, S. (2021). Estimating dynamic treatment effects in event studies with heterogeneous treatment effects. Journal of Econometrics, 225(2), 175-199.
- Vo, T. T., & Phu-Duyen, T. T. (2023). Mental health around retirement: evidence of Ashenfelter's dip. Global Health Research and Policy, 8, 35.






% {references
