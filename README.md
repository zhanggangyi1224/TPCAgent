<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/logo-dark.png">
  <img alt="TPCAgent" src="images/logo.png" height="110">
</picture>

# TPCAgent: Confining the Language Model to Translation for Verified Open-Ended Travel Planning

[![TPC@IJCAI2026](https://img.shields.io/badge/TPC%40IJCAI2026-1st%20Place-gold.svg)](https://chinatravel-competition.github.io/IJCAI2026/) [![ChinaTravel](https://img.shields.io/badge/Benchmark-ChinaTravel-blue.svg)](https://github.com/LAMDA-NeSy/ChinaTravel) [![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE) [![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg)](https://www.python.org/)

Gangyi Zhang<sup>1</sup>, Zhuolin Li<sup>2</sup>, Junyi Liu<sup>2</sup>, Qinzhe Wang<sup>2</sup>, Hanchen Wang<sup>3,†</sup>

<sup>1</sup>National University of Singapore &nbsp;&nbsp; <sup>2</sup>University of New South Wales &nbsp;&nbsp; <sup>3</sup>University of Technology Sydney

<sup>†</sup>Corresponding author &nbsp;·&nbsp; Team Antarctic penguins

[Paper (coming soon)] • [<a href="https://github.com/LAMDA-NeSy/ChinaTravel">Benchmark</a>] • [<a href="https://huggingface.co/datasets/LAMDA-NeSy/ChinaTravel">Dataset</a>] • [<a href="https://chinatravel-competition.github.io/IJCAI2026/">Competition</a>]
</div>

Official implementation of the paper *TPCAgent: Confining the Language Model to Translation for Verified Open-Ended Travel Planning*.

**1st place, the 2nd Travel Itinerary Planning Challenge for AI Agent (TPC@IJCAI2026), held at IJCAI-ECAI 2026.** TPCAgent is a neuro-symbolic travel planner for the [ChinaTravel](https://github.com/LAMDA-NeSy/ChinaTravel) benchmark: the language model only translates a free-text request into a constraint program and corrects that program, and every step after that is deterministic and independently verifiable.


## 🌟 Highlights
- **The language model only translates**: four stages carry a request to a plan: request interpretation, constraint stabilization, symbolic planning, and verified refinement. Only the first two use the language model, and there only to produce and correct the constraint program.
- **Text-anchored clause verifier**: the request text, not the model output, is the authority for templated clause families, so polarity inversions, dropped exclusion lists and mis-scoped budget accumulators are corrected before planning.
- **Gated repair battery**: a memoized depth-first search with slack-aware ranking builds the itinerary; four feasibility repairs and twelve soft-metric stages follow, each gated by an acceptance test matched to the defect it repairs, inside a crash-isolated execution layer.
- **Familiarization split**: **97.70** Overall on 100 queries (**95.69** averaged over four re-runs); an in-sample ablation raises feasibility from **62 to 91** without changing the search code.
- **Held-out evaluation**: ranked **first at 37.04** Overall on the organizers' held-out requests, with a structurally valid plan for every request. The held-out constraint-type set strictly extends the familiarization set, and the 24 added types carry 59% of its constraint mass.

## 📰 News
- **[2026-12]** 📦 Code released.
- **[2026-09]** 📝 Invited to submit an extended paper to the *Frontiers of Computer Science* special issue *Frontiers of AI and Data Science Competitions (2026)*.
- **[2026-08]** 🏆 **TPCAgent** ranked **1st** on the held-out evaluation of **TPC@IJCAI2026**, held at IJCAI-ECAI 2026.


## 🔍 Overview of TPCAgent

<div align="center">
  <img src="images/overview.png" width="95%" alt="Overview of TPCAgent">
  <p><em>Figure 1: Overview of TPCAgent. (a) With reference fields stripped, the language model translates the request into a requirement list and then into a DSL program. (b) Checks, disjunction handling and the clause verifier, which re-reads the request text, stabilize it into the constraint program C. (c) Bundle enumeration and depth-first search, ordered by the slack-aware ranking h<sub>i</sub>, build a database-grounded itinerary; the dashed frame marks the base inherited from UrbanTrip, although the joint bundle scoring and the search memoization inside it are new. (d) Four feasibility repairs and twelve soft-metric stages, each gated against C. (e) Source-anchored polarity repair. The execution layer shards queries over up to eight crash-isolated workers.</em></p>
</div>


## 📊 Results

<div align="center">
  <img src="images/failure_taxonomy.png" width="45%" alt="Failure taxonomy on the familiarization split">
  <img src="images/heldout_histogram.png" width="45%" alt="Unsatisfied constraints per held-out plan">
  <p><em>Figure 2 (paper Figs. 3 and 4): (left) Failing familiarization queries fall from 20 to 9 to 7 to 2 across four configurations (PLANNER: a generated constraint fails; TRANSL: every generated constraint holds but a reference constraint fails; ENV: schema or commonsense validation fails); the first bar is an intermediate run with an incomplete clause-verifier rule set (FPR 80), not a row of the ablation table below; (right) unsatisfied logical constraints per held-out plan, from the official per-query diagnostics (dashed line: 13.75, the mean number of executable constraints per query).</em></p>
</div>

### Cumulative ablation on the familiarization split (100 queries, in-sample)

| Configuration (cumulative) | C-LPR | FPR | Overall |
| :--- | :---: | :---: | :---: |
| Robust extraction, 8192 tokens | 92.16 | 62 | 76.59 |
| + grammar–prompt alignment | 95.49 | 73 | 83.20 |
| + clause verifier | 98.83 | 91 | 93.83 |
| + numbered-register synthesis | 98.20 | 93 | 94.68 |
| + local plan repair *(submitted)* | 99.82 | 98 | **97.70** |

> *The search code is identical in every row. Row three also extends the repair battery and row five also changes the clause verifier and two soft-metric stages, so neither row isolates the component it is named after. Four later re-runs of the submitted configuration, each from an empty translation cache, scored 95.87, 94.58, 96.49 and 95.80 (mean 95.69).*

### Held-out evaluation (organizers' official scoring)

| EPR-micro | EPR-macro | C-LPR | FPR | DAV / ATT / DDR | Overall |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 100.00 | 100.00 | 64.96 | 2.00 | 0.00 / 0.00 / 0.00 | **37.04** |


## ⚙️ Installation

Requires Linux or WSL2, Bash, and Python 3.12.

```bash
git clone https://github.com/zhanggangyi1224/TPCAgent.git
cd TPCAgent
python -m pip install -r requirements.txt
```

**Data** (not included; obtain from [ChinaTravel](https://github.com/LAMDA-NeSy/ChinaTravel) and the [competition site](https://chinatravel-competition.github.io/IJCAI2026/)): both `chinatravel/environment/database/` and `database_en/`, and the 100 [familiarization records](https://chinatravel-competition.github.io/IJCAI2026/TPC_IJCAI_2026_phase2_familiar_100_data.zip) as `chinatravel/data/en/phase2_familiar_EN/`, with their file names (without `.json`) listed one per line in `chinatravel/evaluation/default_splits/phase2_familiar.txt`. The `phase2_heldout_sim` split is not an official download: `python scripts/make_heldout_sim.py --src chinatravel/data/en/phase2_familiar_EN --split-src chinatravel/evaluation/default_splits/phase2_familiar.txt` builds it as an oracle-stripped copy of the familiarization split.

**Model**: Qwen3.6-27B served through SGLang 0.5.10.post1. The paper's runs used two A800 GPUs (`TP=2`); allow roughly 60 GB or more of GPU memory for BF16 serving. The planner itself runs on CPU.

## 🚀 Quick Start

```bash
bash scripts/validate_report.sh                                          # model already served at http://127.0.0.1:30000/v1
MODEL_DIR=/data/models/Qwen3.6-27B TP=2 bash docker/run_single_instance.sh  # start SGLang, then validate
CHINATRAVEL_OPENAI_BASE_URL="https://your-server.example/v1" \
  bash scripts/validate_report.sh                                        # remote model server
```

Validation runs all 100 simulation queries with fresh translations, then the official evaluator; plans go to `results/`, logs and snapshots to `validation_runs/`. Set `CHINATRAVEL_OPENAI_API_KEY` if the server needs authentication. See [GPU/Docker setup](docker/README.md) for serving details. Smaller local models can be tried through Ollama (`OLLAMA_TAG=<tag> python run_tpc.py --index <query-id> --method <new-name>`); this is not a reproduction of the paper.

## 🧪 Reproducing the Paper

**Submitted configuration (Section 7.3; the last row of the ablation table and the re-runs).** The commands read `agent_env/config.toml`; create it first from the shipped configuration, which differs from the submitted one only in the default `split` that `--split` overrides:

```bash
cp agent_env/config.toml.tpcagent agent_env/config.toml
python agent_env/scripts/solve_script_with_harness.py --config agent_env/config.toml \
  --harness tpcagent --lang en --split phase2_heldout_sim --limit 100 \
  --method TPCAgent_Qwen3.6-27B_en
python eval_with_oracle.py tpc --splits phase2_familiar \
  --method TPCAgent_Qwen3.6-27B_en --preference --lang en
```

**Held-out constraint-type analysis (Section 9).** All inputs are public:

```bash
sh paper/analysis/fetch_inputs.sh <dir>
python3 paper/analysis/heldout_type_analysis.py <dir> <familiarization-json-dir>
```

The expected output is `paper/analysis/heldout_type_analysis_output.txt`.

**Figures.** `python3 paper/figures/gen_architecture.py paper/figures/architecture.svg` (Fig. 1), `python3 paper/figures/gen_failure_taxonomy.py` (Fig. 3), `python3 paper/figures/heldout_histogram.py` (Fig. 4).

A new run is not guaranteed to reproduce the reported numbers exactly; the paper reports the run-to-run variation. The held-out score comes from the organizers' official evaluation and is not reproduced by these commands. The evaluator (`eval_tpc.py`, `eval_with_oracle.py` and the code in `chinatravel/evaluation/`) is the one bundled with the submitted archive and tracks ChinaTravel `main` at commit `456b60a28ce0626875a968666c07094e3c90520e`.

## 📁 Repository Structure

| Path | Contents |
| :--- | :--- |
| `chinatravel/agent/tpc_agent_penguins/` | TPCAgent: translation and reflection (`nl2sl_hybrid_*.py`, `prompts_*.py`), constraint stabilization (`dsl_canonicalizer.py`, `constraint_coverage.py`), symbolic planner (`v6.py`), gated repairs (`enrich/`), fallback plan |
| `agent_env/` | ChinaTravel agent harness (upstream) with our crash-isolated supervisor, `tpcagent` runner and the configuration used for the paper's runs |
| `scripts/validate_report.sh` | End-to-end reproduction: inference, then the official evaluator |
| `docker/` | SGLang serving and container setup |
| `chinatravel/` | ChinaTravel environment, loaders and evaluator (upstream) |
| `paper/` | Sources of the paper's figures and the held-out constraint-type analysis |
| `tests/` | Unit tests (`python -m pytest tests`, requires the databases) |

Some source comments and docstrings predate the paper and are out of date (e.g., `tpc_agent.py` states a 45-second enrichment reserve; the code uses 60 seconds); where they differ from the paper, follow the paper.


## 📑 Citation

If you find TPCAgent useful in your research, please cite our work:

```bibtex
@misc{zhang2026tpcagent,
  title={TPCAgent: Confining the Language Model to Translation for Verified Open-Ended Travel Planning},
  author={Zhang, Gangyi and Li, Zhuolin and Liu, Junyi and Wang, Qinzhe and Wang, Hanchen},
  year={2026},
  url={https://github.com/zhanggangyi1224/TPCAgent}
}
```

## 🙏 Acknowledgments

Our symbolic planner extends the champion solution of the DSL track of the first Travel Planning Competition (TPC@IJCAI2025), released by team UrbanTrip in the ChinaTravel repository; we thank the authors of that solution for making it available. We thank the organizers of the TPC 2026 Travel Planning Competition and the maintainers of the [ChinaTravel](https://github.com/LAMDA-NeSy/ChinaTravel) benchmark. We also thank Liangfei Jin, a member of our competition team, for his contributions during the competition.

## 📄 License

This project is released under the [MIT License](LICENSE). Code inherited from ChinaTravel and UrbanTrip keeps its upstream MIT notice; the ChinaTravel datasets are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and are not redistributed here, except for the route-segment tables in `chinatravel/agent/tpc_agent_penguins/data/segments/`, which we precomputed from the ChinaTravel database (`scripts/build_urbantrip_segments.py`). A few unit-test fixtures adapt requests from the familiarization records and remain under their [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) license.

---

## 📬 Contact
For questions, please open an issue in this repository.
