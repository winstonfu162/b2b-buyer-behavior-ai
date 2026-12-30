# Young, First-Time B2B Technology Buyers and AI

*Survey Evidence and a Proposed Framework*  
Abhiram Yerramsetti, Winston Fu, and Manvik Reddy Remata

This repository contains published survey aggregates, search records and code for comparing technology buyers by age and prior purchasing experience. The available data do not identify buyers who are simultaneously young, new to a category and using AI.

**To reproduce the manuscript, start with [paper_analysis.py](paper_analysis.py).** The [Excel workbook](Supplementary%20File%201.xlsx) preserves a separate analysis with a different set of questions and an earlier search. Its counts and figure labels differ from the manuscript.

| Analysis | Age comparisons | Overall trust in AI | Pass Holm correction at 5% |
|---|---:|---:|---:|
| Manuscript | 22 | 20% | 6 |
| Manuscript sensitivity check | 22 | 22% | 5 |
| Expanded workbook | 27 | 22% | 6 |

## Why the trust estimate matters

The [TrustRadius Gen Z article](https://www.trustradius.com/blog/from-boomers-to-zoomers) reports that 30% of Gen Z buyers and 20% of all buyers trusted AI content always or very often. The [main report, page 6](https://go.trustradius.com/rs/827-FOI-687/images/TrustRadius-Bridging-the-Trust-Gap-B2B-Tech-Buying-in-the-Age-of-AI.pdf#page=6) shows 2% always and 20% very often. Those rounded bars sum to 22%. The underlying counts are unavailable.

Holding the 22 comparisons fixed, the adjusted p value for trust changes from 0.00657 to 0.10026. The other five findings persist. The expanded workbook adds five comparisons, including vendor website use, which passes correction in that analysis. The two sets of six therefore differ.

![Estimated gaps between Gen Z and other buyers, with purchase novelty comparisons](paper_age_familiarity.png)

## Run the analyses

Use Python 3.12 from the repository root. A virtual environment is recommended. The first command below needs only the standard library.

```sh
python paper_analysis.py
python -m pip install -r requirements.txt
python make_charts.py --paper
python analysis.py "Supplementary File 1.xlsx"
python make_charts.py "Supplementary File 1.xlsx"
```

- **Manuscript.** The first command regenerates [Age comparisons.csv](Age%20comparisons.csv) and [AI surveys.csv](AI%20surveys.csv) from the published values in the script. Compare the console output with [paper_results.txt](paper_results.txt). The 22 options include six findings from four survey questions. Estimates assume 185 Gen Z respondents among 2,058 buyers. The script also checks item coverage, subgroup size and 20,000 rounding draws.
- **Workbook.** [analysis.py](analysis.py) reads the workbook and prints the expanded results. See [workbook_results.txt](workbook_results.txt) and the “Gen Z checks” worksheet. The pooled estimate is a heterogeneity diagnostic. The surveys measure different behaviors.
- **Figures.** [make_charts.py](make_charts.py) writes Figures 2 and 3 as PNG and PDF under `figures/paper` or `figures/workbook`. Both modes require the workbook. Paper mode uses the two CSVs and the June G2 sample of 1,038. Workbook mode uses the saved Excel results and an approximate G2 sample of 1,000. Recalculate and save in Excel after changing inputs. [View Figure 2](paper_ai_use.png).

## Search and sources

The [protocol](Protocol.txt), [web queries](Web%20queries.txt) and [search log](Search%20records.csv) document the focused search. Of 120 returned records, 99 remained after deduplication. No joint estimate was identified in the material screened. [retrieve.py](retrieve.py) optionally repeats the index requests with internet access. OpenAlex rate-limited the recorded run. Rankings and access can change.

The [survey register](Survey%20register.csv) describes the separately selected comparison sources. [Web references](Web%20references.csv) maps manuscript citations to live and archived URLs. The workbook's earlier 113-record search should be kept separate.

## Citation and reuse

Use [CITATION.cff](CITATION.cff) and record the commit you used. Code is under [MIT](LICENSE). The authors’ original data compilation and figures are under [CC BY 4.0](LICENSE-DATA.md). Third-party rights remain with their owners.
