# Human Almanac — site text

This file is the manuscript for humanalmanac.org. Every entry and Common
Claim below is the live text: edit it here, commit, and the site updates
itself in a minute or two. (A GitHub Action runs build_text.py, which turns
this file into text-overrides.js; the page loads that over its built-in text.)

Rules of the road:

- Edit the words under each `##` heading freely. Rename an entry by editing
  its `# Entry ...` title.
- Do not change the `[id: ...]` tags or the `##` heading names — the build
  matches on them, and refuses to publish (leaving the old text live) if
  anything is missing or misspelled.
- In an **Answer**, `**100**` renders as the large highlighted number.
  Everywhere else `**word**` is simply bold; inside an Answer use `__word__` for plain bold.
- Key figures lines keep the shape `- Label | Value | Note`.
- Numbers, figures, estimate records, and sources are not in this file;
  they live in index.html and are changed with Bart. If you change a number
  in the prose, the figure and records still say the old one — flag it.


# Entry 001 · Intelligence [id: intelligence]

## Question

How is intelligence distributed, how heritable is it, and what does it predict?

## Answer

In the norming populations behind current tests (reviewed in Plomin & Deary 2015), IQ scores are scaled to a mean of **100** and standard deviation of **15** in the norming population. Within studied populations, twin-study heritability — the share __of variation within a population__ — rises from about **20%** in infancy to perhaps **80%** in later adulthood; measured common DNA variants account for about **19%** of variance (SNP heritability).

## Key figures

- Scale | 100 ± 15 | mean ± SD, by construction
- Twin h², infancy | ~20% | within-population
- Twin h², later adulthood | ~80% | within-population
- SNP h² | 0.19 | SE 0.01, n=269,867

## In brief

- Heritability is about differences within a population, at a given age, in a given environment — it is not a share of one person’s score.
- The rise with age (the Wilson effect) is one of the most replicated findings in behaviour genetics.
- A polygenic score from the largest GWAS explained up to 5.2% of variance in independent samples — prediction is real and, for individuals, weak.

## Figure 1 title

Most people score near 100; the tails are thin — that shape is the finding

## Figure 1 caption

Figure 1. Normal distribution implied by IQ scaling (mean 100, SD 15): about 68% score 85–115, about 95% score 70–130. The curve is a scaling convention fitted to test performance in norming samples, not a law of nature; no single n applies.

## Figure 1 note

68% within 85–115 · 95% within 70–130, by construction

## Figure 1 source line

IQ scaling convention · norming populations, tests re-normed periodically · summarised Plomin & Deary 2015

## Figure 2 title

Heritability of intelligence rises steeply with age

## Figure 2 caption

Figure 2. Twin-study heritability by age, % of variation within population. Ages 9/12/17 whiskers are published 95% confidence intervals (age-group n=2,680 / 4,934 / 3,075 pairs). Infancy (~20%) and later adulthood (~80%, band 60–80% across samples) are review anchors; no interval is published for infancy, so none is drawn. The upward slope, not any single point, is the robust result.

## Figure 2 note

Solid capped whiskers = 95% CIs (ages 9–17). Dashed uncapped = range across adult samples (60–80%), not a CI. Infancy: no interval in review, none drawn.

## Figure 2 source line

Haworth et al. 2010 · n≈11,000 twin pairs, 4 countries · adult/infancy anchors: Plomin & Deary 2015 review

## How it's measured

Intelligence is measured by batteries of cognitive tests (reasoning, vocabulary, working memory, processing speed) whose scores intercorrelate positively — the g factor. Scores are re-normed periodically, which absorbs generational gains (the Flynn effect) into the scale.

## Variation vs. uncertainty

Individual variation is the whole distribution in Figure 1. Estimation uncertainty attaches to heritability points (Figure 2): different twin samples give adult values roughly in the 60–80% range. The two must not be confused: a precise mean can sit atop wide individual spread.

## What would change this entry

Adult twin estimates converging near childhood levels, or SNP heritability failing to rise toward twin estimates as samples grow, would require revising this entry.

## Common misreadings

- “80% heritable” does not mean 80% fixed, or 80% of a person’s IQ. Height is highly heritable and still rose ~10 cm in a century in some countries.
- Within-population heritability says nothing, by itself, about causes of differences between populations.
- A 5-point score gap between two people is well within test measurement error; the scale’s precision is often overstated.

## Search keywords

iq intelligence cognitive ability heritability heritable genes smart test score g factor

# Entry 002 · Personality (Big Five) [id: personality]

## Question

How do the five traits distribute, and how stable are they?

## Answer

Five broad traits — Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism — describe most measured personality variation. Across twin and family studies, genetic differences account for about **40%** of trait differences within populations; rank-order stability over ~7 years rises from **r ≈ .31** in childhood to about **.74** at ages 50–59 (interval-adjusted; Table 3 population estimate .75, 95% CI .69–.81).

## Key figures

- Traits | 5 | O · C · E · A · N
- Heritability (meta-analytic) | ~40% | 62 estimates, n>100,000
- Stability, childhood | r ≈ .31 | ~7-year interval
- Stability, ages 50–59 | r ≈ .74 | interval-adjusted, ~7-year gap

## In brief

- Traits are dimensions, not types: most people sit near the middle of each distribution.
- Shared family upbringing accounts for little of the variation in adult traits in twin models; non-shared environment and measurement error make up most of the rest.
- Average levels also move: conscientiousness and emotional stability tend to rise between ages 20 and 40.

## Figure 1 title

People keep their rank order better as they age — but never perfectly

## Figure 1 caption

Figure 1. Rank-order consistency by age band: population estimates with 95% confidence intervals from Table 3 of the meta-analysis (unadjusted for retest interval; the interval-adjusted anchors in the answer differ by at most .04). Even at the plateau, r ≈ .75 means substantial reshuffling remains; stability is not fixity.

## Figure 1 note

Solid capped whiskers = published 95% CIs for each age band. Holding the retest interval at 6.7 years (abstract anchors) gives .31 in early childhood, .54 in college years, .64 at 30–39, .74 at 50–59.

## Figure 1 source line

Roberts & DelVecchio 2000, Table 3 · 152 longitudinal studies · 3,217 coefficients · age-band N 948–11,340

## Figure 2 title

About 40% of personality differences are genetic in origin — on average

## Figure 2 caption

Figure 2. Heritability of personality by study design, with published 95% confidence intervals for the twin-only (45–49%) and family/adoption (17–28%) estimates. The design gap is itself information: method matters, and any single number should be read as the centre of a range.

## Figure 2 note

Solid capped whiskers = published 95% CIs by design (Table 3: twins k=38, family/adoption k=16). Dashed uncapped whisker on the pooled bar = range across designs (22–47%), not a confidence interval.

## Figure 2 source line

Vukasović & Bratko 2015 · 62 estimates · n>100,000

## How it's measured

Traits are measured by self- or informant-report inventories (dozens to hundreds of items). Scores are continuous and approximately normally distributed in large samples; cut-offs into “types” are editorial, not empirical.

## Variation vs. uncertainty

Individual variation is the full trait distribution; a percentile locates a person in it. Estimation uncertainty is visible in Figure 2: pooled 40%, twin-only 47%, family/adoption 22%.

## What would change this entry

Evidence that shared-environment effects are large in adulthood, or that stability reaches near 1.0, would overturn the picture here.

## Common misreadings

- A trait score is a location in a distribution, not a diagnosis or a destiny.
- “40% heritable” leaves 60% to environment and error — and heritable traits still change across a life.
- Small sex differences in average trait levels coexist with large overlap; see Methods on overlap.

## Search keywords

personality big five ocean extraversion neuroticism conscientiousness openness agreeableness trait stable

# Entry 003 · Adult height by sex (U.S.) [id: height-sex]

## Question

How much do men’s and women’s heights overlap?

## Answer

In 2021–2023, U.S. adult men averaged **175.0 cm** (68.9 in) and women **161.3 cm** (63.5 in) — a mean gap of **13.7 cm**. Because each distribution is about 7 cm wide (SD), the two overlap by roughly a third (about 35% under the normal model): many women are taller than many men.

## Key figures

- Men, mean | 175.0 cm | 68.9 in, age 20+
- Women, mean | 161.3 cm | 63.5 in, age 20+
- Mean gap | 13.7 cm | 5.4 in
- Overlap | ~35% | normal model, see caption

## In brief

- The gap is large by the standards of human traits — about 1.9 SD — yet overlap remains substantial.
- Means describe populations; they predict an individual’s height only loosely (±7 cm is one SD).
- Measured height (NHANES examination) runs below self-reported height; always check which a source used.

## Figure 1 title

A 13.7 cm mean gap, with about a third of the distributions overlapping

## Figure 1 caption

Figure 1. Height distributions as normal curves on measured means (men 68.9 in, women 63.5 in) with weighted SDs computed from the NHANES microdata (men 7.7 cm, n=2,690; women 7.1 cm, n=3,307). The normal shape is an approximation; overlap ≈35% under it. Design-based standard errors of the means (Taylor linearization, strata/PSU) are 0.29 and 0.21 cm; the gap SE, computed jointly (the sexes share PSUs, so it is not the root-sum-square of the two), is 0.30 cm — estimation uncertainty is two orders smaller than individual spread.

## Figure 1 note

Overlap ≈35% under the normal model. Curves = spread of people (SD about 7 cm); inset whiskers = uncertainty in the mean (SE 0.29 cm men, 0.21 cm women), magnified because they are invisible at curve scale. Gap 13.7 cm, approx. 95% interval 13.1–14.3.

## Figure 1 source line

NHANES Aug 2021–Aug 2023, U.S. adults 20+ · measured means, examination n=5,997 with height · SDs 7.7/7.1 cm computed from NHANES microdata (weighted)

## How it's measured

NHANES measures height in mobile examination centres in a nationally representative sample of the U.S. civilian non-institutionalised population. This entry uses the August 2021–August 2023 cycle, adults aged 20 and older.

## Variation vs. uncertainty

Individual variation (SD ≈7–8 cm) dwarfs estimation uncertainty in the means (SEs of 0.2–0.3 cm, computed from the microdata with the survey design). Figure 1 shows variation; the mean gap is known far more precisely than any person’s height can be guessed from sex alone.

## What would change this entry

A new NHANES cycle moving either mean by more than ~1 cm (several standard errors), or microdata SDs differing materially from 7.7/7.1 cm, would update this entry.

## Common misreadings

- “Men are taller than women” is a statement about distributions, not about any two people.
- Averages over all adults 20+ include older cohorts who are shorter; young-adult means run higher.
- Height is highly heritable within populations and still environmentally movable across generations — see Height by country.

## Search keywords

height tall men women sex difference overlap average inches cm

# Entry 004 · Body mass & obesity [id: body-mass]

## Question

How is BMI distributed, and how has it shifted?

## Answer

In 2021–2023, **40.3%** of U.S. adults had obesity (BMI ≥30) and another **31.7%** were overweight — about seven in ten above the healthy-weight range. In 1960–1962 the obesity share was **13.4%**. The distribution did not just widen; it moved.

## Key figures

- Obesity, 2021–23 | 40.3% | adults 20+, age-adjusted
- Overweight | 31.7% | BMI 25–29.9
- Severe obesity | 9.7% | BMI ≥40
- Obesity, 1960–62 | 13.4% | adults 20–74

## In brief

- BMI is weight scaled by height². It classifies populations well and individuals imperfectly (muscle, fat distribution).
- The rise was steepest between 1980 and 2000 and has since plateaued at a high level, with severe obesity still climbing.
- Average measured weight in 2021–23: men 199.0 lb, women 171.8 lb (adults 20+).

## Figure 1 title

Obesity tripled in two generations, then levelled near 40%

## Figure 1 caption

Figure 1. Measured obesity prevalence, ages 20–74, age-adjusted. Every point carries an approximate 95% interval from its published standard error (SE 0.5 in 1960–62 rising to 2.0 in 2021–23; n from 6,126 to 5,249). The 2021–23 point is 40.8% on this 20–74 basis; the headline 40.3% (SE 1.9) covers all adults 20+. The last two intervals overlap widely: a plateau, not a proven decline.

## Figure 1 note

Whiskers = approx. 95% intervals from published standard errors: uncertainty in the estimate, not spread of people. Drawn for every plotted year. Headline 40.3% is ages 20+; the line uses 20–74 throughout so years compare like with like.

## Figure 1 source line

NHES/NHANES measured · NCHS Health E-Stat 111, Table 1 (ages 20–74) · n=6,126 (1960–62) to n=5,249 (2021–23)

## How it's measured

NHANES measures height and weight in examination centres; BMI categories use WHO cut-offs (25, 30, 40). Self-reported surveys (e.g. telephone) systematically understate prevalence.

## Variation vs. uncertainty

Individual variation spans BMI from under 18.5 to over 60; category shares summarise that spread. Estimation uncertainty on national prevalence is roughly ±2 percentage points; the threefold rise is far outside it.

## What would change this entry

Sustained prevalence declines across two NHANES cycles — for example under widespread GLP-1 treatment — would rewrite the plateau described here.

## Common misreadings

- A plateau at 40% is not a return to earlier levels; the level, not just the slope, matters.
- BMI ≥30 is a threshold on a continuum; risk rises gradually, not in a step at 30.
- Cross-country comparisons need measured data on both sides; self-report gaps differ by country.

## Search keywords

bmi obesity overweight weight body mass fat prevalence

# Entry 005 · Lifespan [id: lifespan]

## Question

How long do people live, and how variable is it?

## Answer

U.S. life expectancy at birth was **79.0 years** in 2024 — **76.5** for males, **81.4** for females. That is a period average, not a deadline: a 65-year-old in recent U.S. life tables could expect roughly **19–20 more years**, and individual lifespans spread across many decades around every average.

## Key figures

- Life expectancy at birth | 79.0 yr | U.S., 2024
- Males / females | 76.5 / 81.4 | gap 4.9 years
- At age 65 | ~19.5 yr more | 2023 tables, both sexes
- Global, 2024 | 73.3 yr | UN WPP 2024

## In brief

- Life expectancy at birth is dragged down by deaths at every age; surviving childhood and midlife raises expected total age substantially.
- The sex gap (~5 years in the U.S.) appears in nearly every country with reliable records.
- Maximum lifespan (~122 years, one verified case) has barely moved while averages rose — the distribution compressed more than it stretched.

## Figure 1 title

Women outlive men by about five years in the U.S. — and both gained after 2021

## Figure 1 caption

Figure 1. Period life expectancy at birth, United States, as dumbbells from 2021 (pandemic trough, open dot) to 2024 (filled dot). Whole-population register data; estimation error about ±0.1 year, recorded per estimate. The strip shows individual spread from the 2023 life table: a quarter of deaths before about 71, half before about 83, three-quarters before about 90 — plus expected total age conditional on reaching 65 (about 84.5) and the longest verified lifespan (122.4). Period expectancy is not a forecast for any real cohort.

## Figure 1 note

Register data: estimation error about ±0.1 yr, smaller than the dots at this scale, so it is drawn magnified in the inset. Individual spread is the strip below: quartiles of age at death, not uncertainty.

## Figure 1 source line

NCHS/NVSS period life tables · U.S., 2021 & 2024 · whole-population register data, no sampling n

## How it's measured

Life tables combine registered deaths by age with population estimates (NCHS/NVSS for the U.S.; Human Mortality Database internationally). Period tables freeze one year’s rates; cohort tables follow real generations.

## Variation vs. uncertainty

Individual variation is enormous: in a population with expectancy 79, deaths span infancy to beyond 100. Estimation uncertainty on the national average is a tenth of a year or so. Confusing the two — treating 79 as a personal expiry date — is the central misreading.

## What would change this entry

Mortality shocks (pandemic, opioids, war) move period expectancy by years within a year or two, as 2020–21 showed; this entry updates with each NCHS release.

## Common misreadings

- “Life expectancy was 40 in 1800” mostly reflects child mortality; adults who reached 40 often lived to old age.
- Expectancy at birth and expectancy at 65 answer different questions; quoting one for the other misleads.
- Averages hide spread: two populations can share an expectancy with very different age patterns of death.

## Search keywords

lifespan life expectancy how long live mortality death age survival

# Entry 006 · Educational attainment [id: education]

## Question

How is schooling distributed, and how heritable is it?

## Answer

Across the OECD, **42.7%** of adults aged 25–64 held a tertiary qualification in 2025; in the United States the share was **52.2%**. Within studied populations, twin studies attribute about **40%** of variation in years of schooling to genetic differences — a statement about variation under current institutions, not about what schooling could be.

## Key figures

- Tertiary, OECD avg | 42.7% | ages 25–64, 2025
- Tertiary, U.S. | 52.2% | ages 25–64, 2025
- Below upper secondary, U.S. | 7.7% | ages 25–64
- Twin heritability | ~40% | years of schooling

## In brief

- Attainment has risen every generation in the OECD; young adults (25–34) exceed the 25–64 average almost everywhere.
- Schooling correlates with cognitive performance (phenotypic r ≈ 0.50 in the samples summarised by Rietveld et al. and Lee et al.) and with earnings; correlation is not the whole causal story in either direction.
- A polygenic score for attainment from 1,131,881 people (Lee et al. 2018) explains about 11% of variance in attainment — meaningful at group level, weak for any one child.

## Figure 1 title

52.2% of U.S. working-age adults hold a tertiary qualification, above the OECD 42.7%

## Figure 1 caption

Figure 1. Highest attainment of U.S. adults 25–64 in 2025 as a single 100% stack: below upper secondary 7.7% (SE 0.10), upper secondary or post-secondary non-tertiary 40.1% (SE 0.18), tertiary 52.2% (SE 0.19); standard errors from the OECD Data Explorer (NEAC distribution dataset). The dashed tick shows the OECD-average tertiary share, 42.7%, measured from the right. Tertiary spans short-cycle programmes through doctorates (ISCED 5–8); it is not synonymous with a bachelor degree.

## Figure 1 note

Whiskers below the stack = approx. 95% intervals from published standard errors: uncertainty in the estimate, not spread of people. Tertiary SE 0.19 points (51.8–52.6%). No SE is published for the OECD average; comparability (what counts as tertiary) is the larger uncertainty.

## Figure 1 source line

OECD Education at a Glance 2026, Table A1.1 · reference year 2025 · U.S. SEs from OECD Data Explorer NEAC dataset

## How it's measured

Attainment is recorded by qualification level (ISCED) in labour-force surveys and censuses; years of schooling is the quantitative-genetics phenotype. Definitions differ across countries in ways that move percentages by points.

## Variation vs. uncertainty

Individual variation runs from no schooling to doctorates within every country. Estimation uncertainty on national shares is small; comparability uncertainty (what counts as tertiary) is larger and stated on the figure.

## What would change this entry

A reversal of generational attainment gains, or heritability estimates collapsing under within-family genomic designs, would require revision.

## Common misreadings

- 40% heritable does not mean schools or money do not matter; it describes variation around a mean that policy demonstrably moves.
- Tertiary share is not a measure of what graduates know; it counts credentials.
- Between-country attainment gaps reflect institutions and history; within-country heritability does not explain them.

## Search keywords

education school degree college university attainment years schooling heritable

# Entry 007 · Income [id: income]

## Question

How is income distributed within a country?

## Answer

Median U.S. household income was **$83,730** in 2024. The top fifth of households received **52.2%** of all household income; the bottom fifth received **3.1%**. Income at the 90th percentile was **12.6×** income at the 10th. The distribution is long-tailed: the mean sits far above the median.

## Key figures

- Median household income | $83,730 | U.S., 2024
- Top quintile share | 52.2% | of aggregate income
- Bottom quintile share | 3.1% | of aggregate income
- 90th / 10th ratio | 12.61 | money income

## In brief

- Quintile thresholds, 2024: bottom fifth ≤$34,510; middle fifth up to $105,500; top fifth above $175,700; top 5% at $335,700+.
- The Gini index was 0.488 in 2024 — one number summarising the whole curve in Figure 1, and hiding its shape.
- Household income mixes earners, household size, and age; per-person and equivalence-adjusted distributions look different.

## Figure 1 title

The top fifth receives more income than the bottom four-fifths combined

## Figure 1 caption

Figure 1. Percentile ladder of U.S. household money income, 2024: income at the 20th, 50th, 60th, 80th, and 95th percentiles, median whisker = Census 90% margin of error. Quintile shares with their margins of error are drawn in Figure 2. Money income excludes capital gains and most in-kind benefits and is before tax.

## Figure 1 note

Top fifth 52.2% (90% CI 51.8–52.6); bottom four-fifths together 47.8%. Whisker on the median = published 90% margin of error (±$1,050); other thresholds carry no published MOE in Table A-3, so none is drawn. The income definition matters more than sampling error.

## Figure 1 source line

Census CPS ASEC 2025 supplement (2024 incomes) · 55,701 households interviewed · MOEs from P60-286 Tables A-1/A-3

## Figure 2 title

Every quintile share carries a published margin of error — all are small beside the shares

## Figure 2 caption

Figure 2. Quintile shares of aggregate household money income with 90% intervals from Table A-3 margins of error. The top fifth (52.2%, 51.8–52.6) exceeds the bottom four-fifths combined (47.8%) by a margin far outside sampling error.

## Figure 2 note

Whiskers = Census 90% intervals from published margins of error: uncertainty in the estimate, not spread of incomes. Thresholds in Figure 1 other than the median have no published MOE, so none is drawn there.

## Figure 2 source line

Census CPS ASEC 2025 supplement (2024 incomes) · P60-286 Table A-3 · 90% margins of error ±0.06 to ±0.37 points

## How it's measured

The Census Bureau’s Current Population Survey (ASEC supplement) asks households about money income; the 2025 CPS ASEC weighted response rate was 62.0%, and Census adjusts weights for nonresponse — a bias risk sampling error alone does not capture. Top-coding and non-response at the very top mean survey data understate the extreme tail; tax data complement it.

## Variation vs. uncertainty

Individual variation is the subject: incomes span from zero or negative to millions. Estimation uncertainty is published as 90% margins of error — ±$1,050 on the median, ±0.06 to ±0.37 points on quintile shares (Table A-3) — and drawn where published. Definitional uncertainty (pre/post tax, household vs person) is larger and named on the figure.

## What would change this entry

A different income concept (post-tax, equivalence-adjusted) is not a correction but a different entry; this entry updates annually with Census releases.

## Common misreadings

- Median household income is not what a typical worker earns; households contain varying numbers of earners.
- Quintiles are snapshots: households move between them across years and the life cycle.
- A rising top share can coincide with rising incomes at every quintile; shares and levels answer different questions.

## Search keywords

income money earnings salary wages median inequality gini rich poor quintile

# Entry 008 · Height by country [id: height-country]

## Question

How tall are nations, and how fast did they grow?

## Answer

Nineteen-year-old men in the Netherlands averaged **183.8 cm** in 2019, the tallest national mean measured; Dutch women averaged **170.4 cm**, also first. National means for men span **23.7 cm** from the Netherlands to Timor-Leste (160.1 cm) — wider than the average sex gap within a country.

## Key figures

- Tallest men | 183.8 cm | Netherlands, age 19, 2019
- Tallest women | 170.4 cm | Netherlands, age 19, 2019
- U.S. men / women | 176.9 / 163.3 | cm, age 19, 2019
- Range of national means | ~24 cm | men, tallest to shortest

## In brief

- Age 19 is used because growth is essentially complete and cohorts are comparable; all-adult averages run lower.
- Dutch 19-year-old men gained 3.2 cm between 1985 (180.6 cm) and 2019 (183.8 cm) in these estimates; some countries stagnated or shrank.
- Within every country, individual SD is ~7 cm, so national distributions overlap heavily even 10 cm apart in means.

## Figure 1 title

The tallest nations cluster in northern and Balkan Europe

## Figure 1 caption

Figure 1. Modelled mean height of 19-year-old men, 2019. Every dot carries its published 95% uncertainty interval (Netherlands 181.5–186.2 cm; Denmark, the narrowest, 181.1–182.7; Iceland, the widest, 178.4–185.8). The bottom strip shows individual spread (SD about 7 cm): estimation uncertainty on a mean and variation between people are different quantities. Axis from 155 cm.

## Figure 1 note

Whiskers = 95% uncertainty intervals: uncertainty in each national mean, not spread of people (strip below). The top six overlap heavily: their order is within noise.

## Figure 1 source line

NCD-RisC Lancet 2020 - pooled total 2,181 studies, about 65 million participants across 200 countries (not per-country n) - age 19, 2019 - intervals from the country data file

## How it's measured

NCD-RisC pools measured (not self-reported) height studies and models national means with a Bayesian hierarchical model. Estimates carry uncertainty intervals of a few centimetres for data-sparse countries.

## Variation vs. uncertainty

Two spreads must be kept apart: individual variation within countries (SD ~7 cm, huge overlap) and estimation uncertainty on national means (small for data-rich countries, larger elsewhere). Figure 1 ranks means; it does not separate peoples into tall and short kinds.

## What would change this entry

New pooled estimates (post-2019 cohorts) or measured national surveys contradicting the model for a specific country would update the table.

## Common misreadings

- “The Dutch are tall” describes a mean; a 170 cm Dutch man and a 190 cm man from a shorter-mean country are both unremarkable.
- Secular gains show environment moves means within generations, whatever within-population heritability is.
- Self-reported national averages (often 2–5 cm higher) are not comparable with these measured estimates.

## Search keywords

height country tallest netherlands dutch nation average cm world

# Entry 009 · Fertility (TFR) [id: fertility]

## Question

How far below replacement is the world?

## Answer

Global fertility was about **2.3** births per woman in 2024 (probabilistic median 2.25, 95% prediction interval 2.16–2.34), down from **3.3** in 1990 and about 5 in the 1960s. More than half of countries are already below the replacement level of **2.1**; the lowest national rates (South Korea, Hong Kong) are under **0.75**, the highest (Somalia, Chad, Niger) around **6** — with prediction intervals spanning more than two births where registration is incomplete.

## Key figures

- Global TFR, 2024 | 2.3 | births per woman
- Global TFR, 1990 | 3.3 | births per woman
- Replacement level | ~2.1 | low-mortality settings
- Range across countries | <0.75 to ~6 | 2024

## In brief

- The UN projects global fertility reaching replacement (~2.1) around 2050 and falling to about 1.8 by 2100 (medium scenario).
- Population keeps growing for decades after fertility falls, because large young cohorts reach reproductive age — momentum.
- Ultra-low fertility (<1.4) now characterises much of East Asia and parts of Europe.

## Figure 1 title

Fertility spans an eightfold range across countries

## Figure 1 caption

Figure 1. Total fertility rate, 2024, as sorted dots with UN 95% prediction intervals from the probabilistic projections (median shown; intervals reflect uncertainty in current levels and near-term trajectories, and are widest where birth registration is incomplete). Median country 1.92 and the 117-of-217 (54%) below-replacement share are computed from the World Bank series for 2023. World 2.25 is population-weighted; median-country 1.92 is unweighted — the gap is weighting, not disagreement. TFR is a period snapshot; individual family sizes range from zero upward within every country.

## Figure 1 note

Whiskers = UN 95% prediction intervals: uncertainty in the estimate, not spread of family sizes. Widest where registration is least complete (Chad 4.3–7.1); the top three are indistinguishable. Diamond = median country 1.92, aggregate-only, no interval published.

## Figure 1 source line

UN WPP 2024 probabilistic projections (2024 median + 95% prediction interval) · median/share computed from World Bank WDI 2023, 217 economies

## How it's measured

TFR combines registered or surveyed births by mother’s age with population estimates (UN WPP synthesises censuses, surveys, and vital registration). Where registration is incomplete, estimates carry wider uncertainty.

## Variation vs. uncertainty

Individual variation: completed family sizes range from zero to ten-plus within every country; TFR is a mean of a wide, skewed distribution. Estimation and trajectory uncertainty are drawn as UN 95% prediction intervals — ±0.1 births globally, but more than ±1 birth in Chad and Somalia, where registration is incomplete.

## What would change this entry

Fertility rebounds in ultra-low countries, or faster declines in sub-Saharan Africa, would move the UN medium scenario — projections are scenarios, not predictions.

## Common misreadings

- TFR below 2.1 does not mean population falls immediately; age structure decides timing.
- Period TFR understates completed fertility when births are being postponed, and overstates it when postponement ends.
- Replacement is ~2.1 only where child mortality is low; it is higher where mortality is high.

## Search keywords

fertility birth rate children per woman tfr replacement babies born

# Entry 010 · Life expectancy by country [id: life-expectancy-country]

## Question

How large are national longevity gaps?

## Answer

Life expectancy at birth reached **73.3 years** globally in 2024 (95% prediction interval 72.9–73.7), up 8.4 years since 1995. The national range is about **31 years**: Hong Kong (85.6) and Japan (84.9) lead, while Nigeria sits at **54.6** with a 95% prediction interval of 53.0–56.3. Where you are born remains one of the strongest predictors of how long you live.

## Key figures

- Global, 2024 | 73.3 yr | up 8.4 since 1995
- Highest large populations | 84+ yr | Hong Kong, Japan, S. Korea
- Lowest | ~55 yr | Nigeria, Chad
- Projected global, 2054 | 77.4 yr | UN medium scenario

## In brief

- The UN projects global expectancy around 77.4 years by 2054 under its medium scenario.
- Gaps reflect child mortality, infectious disease, cardiovascular deaths, injuries, and health systems in different mixes by country.
- Within-country gaps (by income, region, sex) can rival between-country gaps; national means hide them.

## Figure 1 title

A roughly 30-year gap separates the longest- and shortest-lived nations

## Figure 1 caption

Figure 1. Period life expectancy at birth, 2024 probabilistic medians with 95% prediction intervals, and the between-country range of means as a strip below. Small states (Monaco, San Marino) estimate higher still but on tiny populations. Nigeria is an open dot — modelled with incomplete death registration — and its interval (53.0–56.3) is quantified, not hand-waved. Individual lifespans vary by decades within every country.

## Figure 1 note

Whiskers = UN 95% prediction intervals: uncertainty in the estimate, not spread of lifespans. Nigeria (open dot, incomplete registration) spans 53.0–56.3; the top four overlap — ranks within noise.

## Figure 1 source line

UN WPP 2024 probabilistic projections (2024 median + 95% prediction interval) · whole-population estimates, no sampling n

## How it's measured

UN WPP combines vital registration, censuses, and surveys into model life tables. High-income countries register essentially all deaths; estimates elsewhere rely more on models and carry wider intervals.

## Variation vs. uncertainty

Individual lifespans vary by decades within every country. Estimation and trajectory uncertainty are drawn as UN 95% prediction intervals: under a year wide for register-based countries, 3.3 years wide for Nigeria. Figure 1 compares means; distributions overlap everywhere.

## What would change this entry

Mortality crises or rapid child-survival gains in low-expectancy countries would narrow the range fastest; the entry updates with each WPP revision.

## Common misreadings

- Life expectancy at birth is not the age most adults die at; in U.S. life-table studies the modal age of death sits in the 80s (about 83-86 for men and 86-90 for women by education group, Brown et al.).
- Rankings separated by tenths of a year are not meaningful differences.
- A country can gain expectancy while its old-age mortality stagnates, if child deaths fall — check the age pattern.

## Search keywords

life expectancy country longest japan hong kong nigeria longevity nation

# Entry 011 · Population aging [id: aging]

## Question

How old is each society becoming?

## Answer

About **10%** of the world’s people were 65 or older in 2024, roughly double the 1950 share. Japan’s median age is about **49**; Niger’s is about **15**. By the late 2070s the UN projects more people aged 65+ (**2.2 billion**) than children under 18 — a first in human history.

## Key figures

- World 65+ share, 2024 | ~10% | about 830 million people
- Median age, Japan | ~49 yr | oldest large population
- Median age, Niger | ~15 yr | among the youngest
- 65+ in late 2070s | 2.2 billion | exceeds under-18s

## In brief

- Aging is driven first by falling fertility (fewer young people) and second by rising survival.
- 63 countries’ populations have already peaked; in that group the 65+ share rises from 17% (2024) toward 33% (2054) in UN projections.
- Old-age dependency ratios translate age structure into workers-per-retiree arithmetic; the ratio, not the headcount, strains pension systems.

## Figure 1 title

Median age spans more than three decades across countries

## Figure 1 caption

Figure 1. Median age of the population (2023; world value approximate, graded B; Japan graded A on complete registration, Niger B as modelled), with medians placed on a 0–100 age axis below: half of Japan is older than 49, half of Niger younger than about 15. No interval is published for median age; Figure 2 shows the underlying age structure. Whole-population estimates; no sampling n.

## Figure 1 note

Diamonds = aggregate-only medians: no interval is published for median age, so none is invented — the quantified structure is Figure 2 (65+ share: Japan 29.6%, world 10.0%, Niger 2.6%). Japan–Niger median gap is 33.8 years.

## Figure 1 source line

UN WPP 2024 - median age, 2023 (world approximate) - whole-population estimates, no sampling n

## Figure 2 title

Age structure, not just median age: Japan is old, Niger is young, the world is between

## Figure 2 caption

Figure 2. Age structure in 2023. The median-age gap in Figure 1 is this shape difference: a young population is a wide base, an old population a wide top. Shares are whole-population estimates; no sampling interval applies, and modelled countries (Niger, Chad) carry wider model uncertainty than Japan.

## Figure 2 note

Each bar is one population split into under-15 / 15–64 / 65+. Japan has nearly three times the world share aged 65+ (29.6% vs 10.0%) and about eleven times Niger’s (2.6%); Niger has nearly half its people under 15. Old-age share, not median age alone, is the pension arithmetic.

## Figure 2 source line

UN WPP 2024 population by 5-year age group (percentage file), 2023 · whole-population estimates

## How it's measured

Age structures come from censuses and population registers, projected by the UN cohort-component method: age everyone one year, add births, subtract deaths, add net migration.

## Variation vs. uncertainty

Within countries, regions and cities differ sharply in median age. Estimation uncertainty on current structures is small where censuses are recent; projection uncertainty grows with horizon and is scenario-based, not a confidence interval in the sampling sense.

## What would change this entry

Fertility or migration materially above/below UN medium assumptions — the main levers — would shift projected structures within a decade.

## Common misreadings

- An aging population is not a dying one; total size and age structure move on different clocks.
- Median age rises even if nobody lives longer, whenever births fall.
- “Dependency” is an accounting ratio; health and employment at 65+ vary widely and are separate entries in preparation.

## Search keywords

aging ageing old median age elderly population 65 dependency japan

# Claim · “IQ tests measure nothing real.” [id: iq-nothing]

## Verdict

False

## Why

Scores predict school and job performance, correlate across very different test formats, and show substantial heritability and genomic signal. What they measure is narrower than “intelligence” in everyday speech — that is the defensible version of the claim.

## Argument lines

### Tests are culturally loaded puzzles.

**Strongest form:** Item content can favour schooled populations, and scores rise across generations (Flynn effect).

**Reply:** Cultural loading affects levels and fairness at margins; it does not erase predictive validity within populations, cross-format correlations (g), or biological correlates. A measure can be imperfect and still measure something.

### Scores don’t predict real outcomes.

**Strongest form:** Prediction is far from perfect; motivation, health, and opportunity matter.

**Reply:** Named meta-analyses: Schmidt & Hunter (1998) reported operational validity r=.51 for general mental ability and job performance; Sackett et al. (2024), on 21st-century studies (153 samples, N=40,740), find a smaller corrected validity of .22. The magnitude is disputed; a real, replicable association is not. “Imperfectly” is not “not at all.”

### There’s no biology behind it.

**Strongest form:** No single gene or brain measure explains much variance.

**Reply:** Twin heritability rises to ~80% in later adulthood and SNP heritability is ~0.19 in n=269,867 (Entry 001). Highly polygenic is not non-biological.

## What would change this verdict

Evidence that scores fail to predict outcomes out of sample, or that g dissolves under better measurement, would reopen this verdict.

# Claim · “Heritable means fixed and unchangeable.” [id: heritable-fixed]

## Verdict

False

## Why

Heritability describes variation in a population under current conditions. Height is about 80% heritable within populations (Silventoinen et al. 2003: 30,111 twin pairs, eight countries; men 87–93%, women 68–84% depending on model — Entry 008 records) and national means rose ~10 cm in a century; IQ scores rose across generations while remaining heritable at each age.

## Argument lines

### If genes explain most variation, environment can’t matter.

**Strongest form:** Within a uniform environment, remaining variation is mostly genetic — that part is arithmetic.

**Reply:** Heritability is environment-relative. Change the environment for everyone (nutrition, schooling, lead removal) and the mean moves, whatever the within-population ratio was.

### Heritable traits don’t respond to intervention.

**Strongest form:** Some interventions show fade-out, e.g. early IQ gains from preschool programmes.

**Reply:** Fade-out of one intervention is evidence about that intervention, not about malleability in general. Vision is highly heritable; glasses work.

## What would change this verdict

A demonstration that means of highly heritable traits cannot move under any environmental change would support the claim; the historical record shows the opposite.

# Claim · “Personality is mostly how you were raised.” [id: personality-upbringing]

## Verdict

Unsupported

## Why

Twin models attribute ~40% of trait variation to genetic differences and little to shared family environment; most of the rest is non-shared environment plus measurement error. Parenting matters for many outcomes — adult trait rank order is not mainly one of them.

## Argument lines

### Siblings resemble each other, so upbringing shapes traits.

**Strongest form:** Siblings do resemble each other modestly.

**Reply:** Identical twins resemble each other far more than fraternal twins, and adoptive siblings barely at all on adult traits — the pattern points to genes plus individual experience, not shared household.

### Parents clearly affect children.

**Strongest form:** True for safety, education, values, and opportunity.

**Reply:** Effects on specific outcomes do not imply large effects on broad trait dimensions measured in adulthood. The claim overgeneralises from real but narrower effects.

## What would change this verdict

Adoption or within-family designs showing large shared-environment components for adult Big Five traits would revise this verdict.

# Claim · “Men and women are basically the same height.” [id: same-height]

## Verdict

False

## Why

The U.S. mean gap is 13.7 cm, about 1.9 SD — large for a human trait. At the same time distributions overlap by about 35%, so the claim fails as a statement about averages and holds as a warning against judging individuals.

## Argument lines

### Plenty of women are taller than plenty of men.

**Strongest form:** Correct, and quantified in Entry 003: overlap ≈35%.

**Reply:** Overlap and mean difference coexist. “Basically the same” denies a 13.7 cm gap that no measured national sample contradicts.

## What would change this verdict

Measured national samples showing a near-zero mean gap would overturn this; none exist in NHANES or NCD-RisC data.
