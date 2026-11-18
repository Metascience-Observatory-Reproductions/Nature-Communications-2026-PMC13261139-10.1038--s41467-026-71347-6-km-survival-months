# Reproducing data in "A deep learning–based digital biopsy for predicting early recurrence in gastric cancer" with a random number generator

**Summary**
- All 464 event times (rows with `Status` = 1) on four Kaplan–Meier source-data sheets, Figure 3J, 3K, 4H and 4I, are reproduced to the printed two decimals by R's default generator: `set.seed(2025)`, `888`, `999` and `777` respectively, followed by `runif(n, lo, hi)` calls, one per 12-month interval and risk group.
- Each sheet's event times form one unbroken stream (stream position = event number) with no draw skipped. The 5 intervals are 0–12, 12–24, ... 48–60 months, and the draws never fall within 0.1 month (0.5 month for Figure 4H) of an interval boundary.
- The paper presents these sheets as Source Data for patient survival curves of real cohorts. Row counts equal the cohorts' stated sizes (215, 195, 286, 212). It does not say the survival times are simulated.
- Recomputed log-rank P values match the figure legends for Figures 3K, 4H and 4I (to the printed digits). For Figure 3J the recomputed P is 0.0046 against the legend's 0.006.

## Paper

Ping'an Ding, Sheng Chen, Honghai Guo, Sen Yang, Xiyue Wang, Xiao Han, Jiaxuan Yang, Haotian Wu, Jiaxiang Wu, Yuan Tian, Wenqian Ma, Xiaolong Li, Zhenjiang Guo, Renjun Gu, Lilong Zhang, Ning Meng, Yueping Liu, Lingjiao Meng, Qun Zhao. "A deep learning–based digital biopsy for predicting early recurrence in gastric cancer." *Nature Communications* 17, 5220 (2026).
DOI: [10.1038/s41467-026-71347-6](https://doi.org/10.1038/s41467-026-71347-6) · Europe PMC: [PMC13261139](https://europepmc.org/article/PMC/PMC13261139)

## Dataset

The Source Data file (`41467_2026_71347_MOESM4_ESM.xlsx`) has, for each Kaplan–Meier figure, a sheet with columns `Months` and `Status`. In the four sheets here, all `Status` 0 rows have `Months` = 60 and come first in each risk group, followed by the `Status` 1 rows (event times, two decimals). The sheets are the Kaplan–Meier panels of the validation cohorts:

- Figure 3J / 3K: Legend of Figure 3J: "Kaplan–Meier survival curves of Internal Validation Cohort I, stratified by risk groups using the Youden index" (log-rank P = 0.006); Figure 3K is the same for Cohort II (exact P = 0.00034). Section "Internal validation of the RSA model": "Internal Validation Set I (Jan 2012–Jan 2014, n = 215) and Internal Validation Set II (Jan 2017–Jan 2019, n = 195)".
- Figure 4H / 4I: Legend: "Kaplan–Meier survival curves of patients in External Validation Cohort I" and "... Cohort II" (exact P = 7.60 × 10 −5 and 8.56 × 10 −4). Section "Multicenter external validation of the RSA model": "External Validation Set I comprised 286 patients from three medical centers in Northern China" and "External Validation Set II consisted of 212 patients".
- Methods, "Clinical outcomes": "Overall survival (OS) was defined as the time from surgery to death from any cause." and "Follow-up was completed in June 2024, with a median duration of 67 months (range, 57–163 months)."
- Data availability: "Participant-level clinical and H&E images are available under restricted access due to patient privacy laws and institutional review board requirements" and "Source data are provided with this paper."

The article never describes the sheet values as simulated, randomly generated or illustrative.

## Finding

The recipe, in R (the language the stream implies; `replay.R` runs it):

```r
set.seed(2025)                      # Figure 3J; 888 for 3K, 999 for 4H, 777 for 4I
x <- c(runif(7,   0.1, 11.9),       # risk group 1: one runif per 12-month interval
       runif(15, 12.1, 23.9),
       runif(15, 24.1, 35.9),
       runif(12, 36.1, 47.9),
       runif(7,  48.1, 59.9),
       runif(7,  12.1, 23.9),       # risk group 2
       runif(14, 24.1, 35.9),
       runif(17, 36.1, 47.9),
       runif(6,  48.1, 59.9))
round(x, 2)                         # = the Status 1 rows of the sheet, top to bottom
```

- **Ranges.** Uniform in `[12k + 0.1, 12k + 11.9]` months, k = 0..4, for Figures 3J, 3K and 4I. For Figure 4H the bounds are `12k + 0.5` and `12k + 11.5`.
- **Counts.** How many draws each interval gets is read off the sheets (the generator does not predict it). They are listed in `replay.py` (`SPEC`) and in `checks.py` output 2. Within each risk group the intervals run in increasing order down the rows.
- **Stream positions.** Figure 3J: 0–55 (group 1), 56–99 (group 2); the other sheets likewise run from 0 to the last event with nothing skipped (Figure 3K 0–106, Figure 4H 0–150, Figure 4I 0–105).
- **Risk groups.** Taken to be the two blocks of rows each sheet lays out (a new block starts where `Status` returns to 0 after events); the paper does not label them in the sheet.
- **Censored rows** (`Status` 0, `Months` 60) are a constant and are not generated.
- **Coverage.** The screen's own replay kit lists 339 of the 464 cells. The other 125 sit in short runs of rows (the first and last intervals of the groups and some short blocks) that it did not list. All are covered here.

Run `python replay.py`; it ends with:

```
464 of 464 event times reproduced by set.seed(seed); runif(n, min, max), at two decimals.
```

`Rscript replay.R` ends with `464 of 464 event times reproduced in R.`

## Published vs generated values

First and last three event times of each sheet; all 464 rows are in `compare.csv`. Generated values are rounded as printed.

<table>
<tr><th>Sheet</th><th>Excel row</th><th>Stream position</th><th>Range (months)</th><th>Months, published</th><th>Months, generated</th></tr>
<tr><td>Figure 3J</td><td>47</td><td>0</td><td>0.1–11.9</td><td>8.74</td><td>8.74</td></tr>
<tr><td>Figure 3J</td><td>48</td><td>1</td><td>0.1–11.9</td><td>5.71</td><td>5.71</td></tr>
<tr><td>Figure 3J</td><td>49</td><td>2</td><td>0.1–11.9</td><td>6.17</td><td>6.17</td></tr>
<tr><td colspan="6" align="center">...</td></tr>
<tr><td>Figure 3J</td><td>214</td><td>97</td><td>48.1–59.9</td><td>57.45</td><td>57.45</td></tr>
<tr><td>Figure 3J</td><td>215</td><td>98</td><td>48.1–59.9</td><td>56.28</td><td>56.28</td></tr>
<tr><td>Figure 3J</td><td>216</td><td>99</td><td>48.1–59.9</td><td>51.29</td><td>51.29</td></tr>
<tr><td>Figure 3K</td><td>43</td><td>0</td><td>0.1–11.9</td><td>0.4</td><td>0.40</td></tr>
<tr><td>Figure 3K</td><td>44</td><td>1</td><td>0.1–11.9</td><td>4.19</td><td>4.19</td></tr>
<tr><td>Figure 3K</td><td>45</td><td>2</td><td>0.1–11.9</td><td>0.82</td><td>0.82</td></tr>
<tr><td colspan="6" align="center">...</td></tr>
<tr><td>Figure 3K</td><td>194</td><td>104</td><td>48.1–59.9</td><td>51.46</td><td>51.46</td></tr>
<tr><td>Figure 3K</td><td>195</td><td>105</td><td>48.1–59.9</td><td>56.7</td><td>56.70</td></tr>
<tr><td>Figure 3K</td><td>196</td><td>106</td><td>48.1–59.9</td><td>53.25</td><td>53.25</td></tr>
<tr><td>Figure 4H</td><td>67</td><td>0</td><td>0.5–11.5</td><td>4.78</td><td>4.78</td></tr>
<tr><td>Figure 4H</td><td>68</td><td>1</td><td>0.5–11.5</td><td>6.91</td><td>6.91</td></tr>
<tr><td>Figure 4H</td><td>69</td><td>2</td><td>0.5–11.5</td><td>1.54</td><td>1.54</td></tr>
<tr><td colspan="6" align="center">...</td></tr>
<tr><td>Figure 4H</td><td>285</td><td>148</td><td>48.5–59.5</td><td>57.68</td><td>57.68</td></tr>
<tr><td>Figure 4H</td><td>286</td><td>149</td><td>48.5–59.5</td><td>49.8</td><td>49.80</td></tr>
<tr><td>Figure 4H</td><td>287</td><td>150</td><td>48.5–59.5</td><td>54.27</td><td>54.27</td></tr>
<tr><td>Figure 4I</td><td>48</td><td>0</td><td>0.1–11.9</td><td>8.22</td><td>8.22</td></tr>
<tr><td>Figure 4I</td><td>49</td><td>1</td><td>0.1–11.9</td><td>5.91</td><td>5.91</td></tr>
<tr><td>Figure 4I</td><td>50</td><td>2</td><td>0.1–11.9</td><td>4.17</td><td>4.17</td></tr>
<tr><td colspan="6" align="center">...</td></tr>
<tr><td>Figure 4I</td><td>211</td><td>103</td><td>48.1–59.9</td><td>49.81</td><td>49.81</td></tr>
<tr><td>Figure 4I</td><td>212</td><td>104</td><td>48.1–59.9</td><td>59.78</td><td>59.78</td></tr>
<tr><td>Figure 4I</td><td>213</td><td>105</td><td>48.1–59.9</td><td>57.75</td><td>57.75</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Cohort sizes.** The sheets have 215, 195, 286 and 212 rows, equal to the paper's cohort sizes. In each, every `Status` 0 row is exactly 60 and the largest event time is 57.64, 58.72, 59.45 and 59.78. The Methods give a median follow-up of 67 months (range 57–163); no `Months` value in any of the 30 Months/Status sheets exceeds 60, and every censored row in all 30 sheets is at exactly 60, so a cut-off at 5 years may apply.
2. **Layout.** Each of the four sheets has just 4 runs of equal `Status` (censored, events, censored, events). Among the other 26 sheets, 22 have between 8 and 428 runs; four (Supplementary Figures 6A, 13B, 13E, 13H) have 4.
3. **Decimals.** 93 of 100, 92 of 107, 138 of 151 and 89 of 106 event times have two decimals (the rest end in 0). Of the other 26 sheets, 25 have no two-decimal event times (with many repeated values, for example 167 distinct values among Figure 7B's 270 event times). Figure 7E has 98 of 110 and shows no interval structure; a screen of its `Months` column with `rngdetect screen` found nothing (`screen/screen_figure7E_months.json`).
4. **Zones left out.** No event time lies in the stripes the recipe leaves out around 12, 24, 36, 48 (and 0 and 60): 0 of 100, 107, 151, 106. If event times were simply uniform on 0–60 the chance of none would be 0.19, 0.17, 2e-06 and 0.17. This assumes uniform event times, which real data need not follow.
5. **Log-rank.** Recomputed from the sheet with the two row blocks as groups: Figure 3K P = 0.000336 (legend 0.00034), Figure 4H P = 7.6e-05 (legend 7.60 × 10 −5), Figure 4I P = 0.000856 (legend 8.56 × 10 −4). Figure 3J: P = 0.00457 (legend 0.006). So the sheets are consistent with the published statistics for three of the four.

## Not explained

- **Figure 3J's P.** The recomputed log-rank P (0.0046) differs from the legend's 0.006; Gehan–Breslow and Tarone–Ware variants give 0.0018 and 0.0028, so none matches. The legend may use a different test, group assignment or data version.
- **Censored rows.** The 444 `Status` 0 rows are constant 60 and are not a generator output. Whether 60 is a data cut-off or a placeholder is not stated.
- **The interval counts.** Why each interval has the count it has (for example 3, 32, 40, 23, 5 in Figure 4H group 1) is not predicted by the generator.
- **Other sheets.** The screen tested 461 numeric columns of the workbook and found only these four sheets (`screen/screen_run_meta.json`). Supplementary Figure 6A has event times with five decimals; it was screened with no match.
- **How the values entered the paper.** A reproduced match does not tell this.

## Open checks

- The authors' code ([github.com/hebeidpa/GC-RC-RSA](https://github.com/hebeidpa/GC-RC-RSA), per "Code availability") was not downloaded or read.
- No earlier version (preprint, thesis) was found by a web search; none was compared.
- The group assignment and the Figure 3J discrepancy could be settled with the authors' participant-level data.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- R's `set.seed(n)` scrambles `n` with 50 steps of `s = 69069 s + 1`, then fills the 624-word Mersenne Twister key with 625 further steps (the first goes to R's position counter). `runif` takes one 32-bit word per double, `word × 2^-32` (R nudges exact 0 and 1 into the open interval, which never happens here), then `min + (max − min) × u`. `replay.py` does this with NumPy's raw `MT19937` words.
- The Excel values are doubles with at most two decimals; a draw reproduces when `|published − generated| ≤ 0.005`.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3J], column 'Months' | — (R's generator) | R: `set.seed(2025)`, then `runif(94, 36.1, 47.9)` | 77–93 | 17 of 17 |
| F1B2 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3J], column 'Months' | — (R's generator) | R: `set.seed(2025)`, then `runif(22, 12.1, 23.9)` | 7–21 | 15 of 15 |
| F1B3 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3J], column 'Months' | — (R's generator) | R: `set.seed(2025)`, then `runif(37, 24.1, 35.9)` | 22–36 | 15 of 15 |
| F1B4 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3J], column 'Months' | — (R's generator) | R: `set.seed(2025)`, then `runif(77, 24.1, 35.9)` | 63–76 | 14 of 14 |
| F1B5 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3J], column 'Months' | — (R's generator) | R: `set.seed(2025)`, then `runif(49, 36.1, 47.9)` | 37–48 | 12 of 12 |
| F2B1 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3K], column 'Months' | — (R's generator) | R: `set.seed(888)`, then `runif(47, 24.1, 35.9)` | 25–46 | 22 of 22 |
| F2B2 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3K], column 'Months' | — (R's generator) | R: `set.seed(888)`, then `runif(25, 12.1, 23.9)` | 7–24 | 18 of 18 |
| F2B3 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3K], column 'Months' | — (R's generator) | R: `set.seed(888)`, then `runif(63, 36.1, 47.9)` | 47–62 | 16 of 16 |
| F2B4 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 3K], column 'Months' | — (R's generator) | R: `set.seed(888)`, then `runif(76, 48.1, 59.9)` | 63–75 | 13 of 13 |
| F3B1 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4H], column 'Months' | — (R's generator) | R: `set.seed(999)`, then `runif(75, 24.5, 35.5)` | 35–74 | 40 of 40 |
| F3B2 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4H], column 'Months' | — (R's generator) | R: `set.seed(999)`, then `runif(35, 12.5, 23.5)` | 3–34 | 32 of 32 |
| F3B3 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4H], column 'Months' | — (R's generator) | R: `set.seed(999)`, then `runif(98, 36.5, 47.5)` | 75–97 | 23 of 23 |
| F3B4 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4H], column 'Months' | — (R's generator) | R: `set.seed(999)`, then `runif(138, 36.5, 47.5)` | 125–137 | 13 of 13 |
| F3B5 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4H], column 'Months' | — (R's generator) | R: `set.seed(999)`, then `runif(151, 48.5, 59.5)` | 138–150 | 13 of 13 |
| F3B6 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4H], column 'Months' | — (R's generator) | R: `set.seed(999)`, then `runif(125, 24.5, 35.5)` | 114–124 | 11 of 11 |
| F4B1 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4I], column 'Months' | — (R's generator) | R: `set.seed(777)`, then `runif(40, 24.1, 35.9)` | 21–39 | 19 of 19 |
| F4B2 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4I], column 'Months' | — (R's generator) | R: `set.seed(777)`, then `runif(57, 36.1, 47.9)` | 40–56 | 17 of 17 |
| F4B3 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4I], column 'Months' | — (R's generator) | R: `set.seed(777)`, then `runif(21, 12.1, 23.9)` | 5–20 | 16 of 16 |
| F4B4 | 41467_2026_71347_MOESM4_ESM.xlsx [Figure 4I], column 'Months' | — (R's generator) | R: `set.seed(777)`, then `runif(98, 36.1, 47.9)` | 85–97 | 13 of 13 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PMC13261139-km-survival-months.csv` | the four sheets, transcribed (`sheet`, `excel_row`, `Months`, `Status`) |
| `workbook_km_sheets.csv` | profile of every Months/Status sheet of the Source Data file |
| `replay.py` | NumPy-only regeneration of all 464 event times; writes `compare.csv` |
| `replay.R` | the same in base R |
| `compare.csv` | published, generated and difference for every event time |
| `checks.py` | the supporting observations above |
| `transcribe.py` | builds the two CSVs from `sources/41467_2026_71347_MOESM4_ESM.xlsx` (needs openpyxl) |
| `screen/` | `rngdetect` outputs: the workbook screen's run metadata and the Figure 7E screen |
| `sources/` | the Source Data workbook (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Acknowledgements). "We also thank the funding agencies for their financial support. Q.Z. is in part supported by the National Natural Science Foundation of China (No. 82573273), the S&T Program of Hebei (23297701Z and 25290101D), the Hebei Province Medical Applicable Technology Tracking Project (GZ20250046), the Hengrui-Hebei Innovative Development Medical Cooperation Program Project (HR202501001), and the Hebei Province Medical Research-Enterprise Joint Innovation Special Project (LH20250005). P.A.D. is in part supported by the National Natural Science Foundation of China (No. 82503478), the Hebei Natural Science Foundation (No. H2025206841), the Hebei Province Medical Research-Enterprise Joint Innovation Special Project (LH20250134), the Hebei Provincial Medical Science Research Project Plan (20260519), and the Hebei Provincial Government Funding Program for Outstanding Clinical Medical Talents (ZF2025180). L.J.M. is in part supported by the Hebei Province Medical Research-Enterprise Joint Innovation Special Project (LH20250167) and the Hebei Provincial Government Funding Program for Outstanding Clinical Medical Talents (ZF2025194). W.Q.M. is supported by the S&T Program of Hebei (grant 242W7713Z). H.H.G. is supported by the Hebei Provincial Government Funding Program for Outstanding Clinical Medical Talents (ZF2026215). X.H. is supported by the Fundamental Research Funds for the Central Universities (20822041J4123)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
