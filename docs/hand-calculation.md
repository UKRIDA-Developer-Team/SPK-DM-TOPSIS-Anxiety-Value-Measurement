# TOPSIS hand calculation (test fixture)

This is the worked example behind `tests/test_topsis.py`. Every number below was calculated step by step with plain
arithmetic, outside the app's TOPSIS module. The tests check the module against these values to 6 decimals.
The same example is shown live on the app's *Cara perhitungan* page.

## Problem

Four students (A–D), three criteria:

| | K1 sleep hours | K2 burnout | K3 financial stress |
|---|---|---|---|
| Type | **cost** (less sleep = more urgent) | **benefit** (more = more urgent) | **benefit** |
| Weight w | 0.5 | 0.3 | 0.2 |
| A | 6 | 7 | 4 |
| B | 8 | 3 | 6 |
| C | 5 | 8 | 2 |
| D | 7 | 5 | 5 |

## Step 1–2: vector normalization, r = x / √Σx²

| | K1 | K2 | K3 |
|---|---|---|---|
| Σx² | 36+64+25+49 = 174 | 49+9+64+25 = 147 | 16+36+4+25 = 81 |
| √Σx² | 13.190906 | 12.124356 | 9.000000 |

| r | K1 | K2 | K3 |
|---|---|---|---|
| A | 6/13.190906 = 0.454859 | 7/12.124356 = 0.577350 | 4/9 = 0.444444 |
| B | 0.606478 | 0.247436 | 0.666667 |
| C | 0.379049 | 0.659829 | 0.222222 |
| D | 0.530669 | 0.412393 | 0.555556 |

## Step 3: weighted matrix, v = w · r

| v | K1 (×0.5) | K2 (×0.3) | K3 (×0.2) |
|---|---|---|---|
| A | 0.227429 | 0.173205 | 0.088889 |
| B | 0.303239 | 0.074231 | 0.133333 |
| C | 0.189525 | 0.197949 | 0.044444 |
| D | 0.265334 | 0.123718 | 0.111111 |

## Step 4: ideal solutions

K1 is a cost criterion, so its best value is the **smallest** v. K2 and K3 are benefit criteria, so their best value is the **largest**.

| | K1 | K2 | K3 |
|---|---|---|---|
| A⁺ (best) | min = 0.189525 (C) | max = 0.197949 (C) | max = 0.133333 (B) |
| A⁻ (worst) | max = 0.303239 (B) | min = 0.074231 (B) | min = 0.044444 (C) |

## Step 5: distances

D⁺ = √Σ(v − A⁺)², D⁻ = √Σ(v − A⁻)². For A:

- D⁺ = √[(0.227429 − 0.189525)² + (0.173205 − 0.197949)² + (0.088889 − 0.133333)²]
  = √[0.001437 + 0.000612 + 0.001975] = √0.004024 = **0.063438**
- D⁻ = √[(0.227429 − 0.303239)² + (0.173205 − 0.074231)² + (0.088889 − 0.044444)²]
  = √[0.005747 + 0.009796 + 0.001975] = √0.017518 = **0.132357**

## Step 6–7: closeness coefficient and rank, Ci = D⁻ / (D⁺ + D⁻)

| Student | D⁺ | D⁻ | Ci | Rank |
|---|---|---|---|---|
| A | 0.063438 | 0.132357 | 0.132357 / 0.195795 = **0.675999** | **1** |
| C | 0.088889 | 0.168039 | **0.654032** | 2 |
| D | 0.108403 | 0.091270 | **0.457098** | 3 |
| B | 0.168039 | 0.088889 | **0.345968** | 4 |

## Why this example

C is the most urgent student on two of the three criteria: it has the least sleep and the most burnout. Yet A ranks
first. C has the lowest financial stress of the group, which puts it exactly on A⁻ for K3, so its D⁺ is large (0.0889).
A is never the extreme on any criterion, so it sits closer to A⁺ overall (D⁺ 0.0634). TOPSIS judges the whole profile
at once, not who wins each column. A test that only checked the obvious winner would not catch a mistake here.

The tests also check:
- multiplying a column by a constant (e.g. hours → minutes) changes nothing;
- doubling all weights changes nothing;
- ties share the best rank (1, 1, 3, 4);
- an all-zero column is ignored with a warning;
- identical students all get Ci = 0.5;
- a single student gets 0.5;
- bad weights or a bad matrix raise a clear error.
