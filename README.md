# Smaller test suites for two combinatorial-testing benchmarks (grep and siena, strength 4)

Two constrained covering arrays for software-testing benchmark models, each smaller than the best size published for that model in the 2023 CT-Competition results (fewer rows is better).

| Model | Strength | Best published (2023 CT-Competition) | This array |
|---|---|---|---|
| grep (INDUSTRIAL_9, Petke et al.'s `grep_v0_1_small`) | 4 | 287 | **281** |
| siena (INDUSTRIAL_13, Petke et al.'s `siena_v0_small`) | 4 | 201 | **188** |

"Best published" is the smallest valid size listed for that model and strength in the CT-Competition 2023 raw results (`results/2023/data/output.csv` in [fmselab/ct-competition](https://github.com/fmselab/ct-competition), gh-pages branch). The models were introduced by Petke, Cohen, Harman and Yoo (IEEE TSE 2015), whose own arrays had 347/298 (grep) and 205/216 (siena) rows with CASA/ACTS. We know of no published 2024 or 2025 results for these models; corrections are welcome.

The arrays were found with AL, the automated learning software developed by MOBLUEHQ.

## Check it yourself

The model files are not included here. Download `INDUSTRIAL_9.ctw` and `INDUSTRIAL_13.ctw` from [fmselab/CIT_Benchmark_Generator](https://github.com/fmselab/CIT_Benchmark_Generator) (`Benchmarks_CITCompetition_2023/EvaluationPhase/CTWedge/`). Then:

```
python3 check_array.py INDUSTRIAL_9.ctw arrays/grep_t4_281.csv 4
python3 check_array.py INDUSTRIAL_13.ctw arrays/siena_t4_188.csv 4
```

The checker uses only the Python standard library. It reads the model, confirms that every row satisfies every constraint, and confirms that every 4-way combination of values that can appear in a valid test appears in at least one row. Both print `VERDICT: PASS` (grep: 6,708 combinations; siena: 5,331).

The CSV header is the model's parameter names in declaration order; each cell is a CTWedge value name.

Model files used (sha256): INDUSTRIAL_9.ctw `da4286afccd085471f8d97d94a998cbb5be7574e0514ae03f24d866af7953c2d`, INDUSTRIAL_13.ctw `2f327801e92ab7c42a7506fcd001310e2f802684526651109b2fd9455dd093b6`.

## Licence

CC BY 4.0 for the arrays; the checker is MIT.
