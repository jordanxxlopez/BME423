# What the final review (Session 27, Dec 2) said, topic by topic

Paraphrased from the live transcript of the final review. Counts are the number of transcript lines (bullets) spent on each topic, used as one input to the emphasis model. This file is source material, not study text.

## Exam format (said at the start)
- Covers 10/21 to 11/30 only (confidence intervals through survival analysis). Design of experiments is NOT on the final (no homework on it).
- 6 to 8 questions.
- One comprehensive question: identify the appropriate test or analysis from a list for each of about 10 to 15 problem descriptions, like the last question of Homework 4. "You won't have to do the calculations for the test, you just have to identify from a list of possible tests the appropriate one." This part can involve material from early in the course.
- Review sources: textbook pages in the syllabus, slides, the last two homework assignments and their solutions, end-of-chapter questions, and the supplemental questions from old homework (posted for the final).

## Confidence intervals (≈19 lines)
- Built from the t test: after rejecting "no difference," ask how big the difference is. The t statistic with (μ1 − μ2) in the numerator is rearranged so the difference in population means sits between two limits: (x̄1 − x̄2) ± t_α(ν)·s(x̄1−x̄2). A 0.05 level gives a 95% interval.
- Example: urine production, placebo vs diuretic, 10 per group; t test rejects, then the CI gives the range for the true difference. "We are 95% confident the true difference is in this range."
- Extended to one mean (sample of LDL vs 100), to two proportions (thrombus example, a z test, could have been chi-square; difference of proportions is Normal), and to one proportion vs a nominal value.
- The CI idea comes back in regression and survival analysis.

## Simple linear regression and correlation (≈33 lines, the longest)
- The key concept "often lost": in the POPULATION there is a line of means, μ_y|x = α + βx, with Normal scatter of y about it that is the same at every x (Martian heights and weights).
- A sample estimates α, β and the scatter. Model of observations y = α + βx + ε. Least squares (Gauss): choose a and b to minimize the sum of squared differences; calculus gives the estimates.
- s_y|x estimates the variability of y at a given x. Interpretation: more overall y variability → larger; if x had no spread it becomes just the SD of y.
- Standard error of the slope: smaller with more points, larger with more scatter about the line, smaller with more spread in x (a line through x values spread wide is more reliable).
- Is there a relationship? Test H0: β = 0 with t = b / s_b. "That's the fundamental inference." If not rejected, the equation is of no use for prediction.
- Confidence intervals for α and β; CI for the line of means at a given x (Martian 40 cm tall); confidence region curves; CI for a single new observation is wider because it predicts actual observations, not the mean line.
- Comparing two regression lines: t test on b1 − b2 with the standard error of the difference.
- Correlation coefficient r: bounded −1 to +1, easier to interpret; no correlation example.

## Multiple linear regression (≈8 lines)
- Same idea with several independent variables, written in vector-matrix form; b = (XᵀX)⁻¹Xᵀy; standard errors.
- F test that all slopes are zero (F table). t test on each coefficient to see which variables matter, then possibly drop one.
- Example: infant systolic blood pressure from birth weight and age, done with lm() in R in discussion; t tests on each predictor.

## Logistic regression (≈10 lines)
- Dependent variable is categorical (CHD yes/no vs age). Linear regression fails: data not Normal, fitted values above 1.
- Model the probability of the outcome at a given x with the logistic function; parameters estimated with glm() in R; output gives estimates, standard errors, tests; probability of CHD rises with age.
- Used a lot in machine learning for classification with a probability.

## Paired t test (≈8 lines)
- Motivated by urine production: different subjects per group → unpaired t test, lots of between-subject variability, looks like no difference. Same subjects under placebo then drug → most went up.
- Data are not independent, so the new random variable is the difference within each subject; test H0 that the mean difference is 0 with a t statistic (needs mean and standard error of the differences; original data Normal).

## Repeated measures ANOVA (≈15 lines)
- Same subjects under several treatments. "The important part is to think about how we decompose all of the variability": between-subjects variability and within-subject variability; within-subject splits into treatment and residual (noise). F = treatment variability relative to residual.
- Ingredients: each subject's mean and sum of squares; each treatment's mean; SS within subjects, SS treatment (treatment means vs grand mean), SS residual by subtraction, then F. "This little diagram really summarizes it."
- Isolating differences: paired comparisons at a smaller significance level (Holm), with the 2 in the standard error because both treatments have the same n.

## McNemar's test (not discussed aloud; on review slide page 36; supplemental Question 2)

## Machine learning (≈25 lines)
- "We're not going to have any computations that require you to do machine learning, but the last question might involve you to select a machine learning approach."
- Clustering (no labels; groups close inside, far apart; k-means; distance is at the heart of it; Euclidean distance in m dimensions; centroids; must choose k a priori; within-cluster variability vs number of clusters to choose k).
- Classification (pre-assigned labels; K-nearest neighbors; food/tomato example: closest 3, two-thirds fruit → fruit).
- Confusion table: accuracy = correct / all; error rate = mistakes / all; sensitivity and specificity; tied to false positives and false negatives from inference.

## Rank tests: idea (≈10 lines)
- For ordered categorical or non-Normal interval data, base inference on ranks; ranking removes the effect of an extreme value (a 100 among values above 1000 just gets rank 1).

## Mann-Whitney (≈8 lines)
- Two groups of different subjects. Under H0, low and high ranks mix in both groups. T = sum of ranks in the smaller group; compare to its expected value; for larger samples T is Normal with known mean and SD; z with the 1/2 correction; ties need a correction.

## Wilcoxon signed-rank (≈7 lines)
- Same subjects, two conditions. Rank the absolute differences, then restore the signs. Under H0 the signed ranks sum to about 0. W is Normal for reasonable n (SD formula in notes); small experiments use the W table; ties need tracking.

## Kruskal-Wallis (≈7 lines)
- Three or more groups of different subjects. Rank everybody together (contrast: same subjects → rank within each subject). Compare each group's mean rank with the overall mean rank (N+1)/2; normalized, it follows a chi-square distribution for larger experiments; tie correction.

## Friedman (≈8 lines)
- Same subjects under several treatments, ranked within each subject. Compare rank sums with the expected rank sum (average rank 2.5 for 4 treatments; 5 subjects → 12.5). Chi-square for larger data sets, Friedman table for smaller ones.

## Survival analysis (≈9 lines; log-rank skipped aloud)
- Studies of limited duration; the outcome of some subjects is unknown at the end (still alive, or lost to follow-up) — censoring.
- The survival table uses each subject's data for as long as it is known; Kaplan-Meier estimate of the survival curve; at any time, the fraction surviving; standard errors; median survival time (time when half are alive, about 8 in the example) and its confidence interval.
- "We can also compare two survival curves" (log-rank) — pages skipped in the review.

## R code (≈5 lines)
- "For the test you mostly need to know how to interpret some R code": lm() and glm() output, kmeans() and knn() output, and survival (Surv, survfit, survdiff). Nothing on neural networks. pairedSamplesTTest() crossed out on the slide.

## Select the test (≈25 lines, worked live)
- Always ask: what type of data (interval, Normal or not; categorical nominal or ordered) and what type of experiment (two groups, three or more, same or different subjects, association).
- Live examples: pancreatic cancer stage across three decades → ordered categorical, different subjects, more than two groups → 17 Kruskal-Wallis. Clarity of instructions (clear/not clear) in three language groups → nominal, three groups → 7 chi-square. Finger length at 12 and 18 in the same girls, not Normal → 10 Wilcoxon.
- The homework 4 list has more entries than the exam list.
