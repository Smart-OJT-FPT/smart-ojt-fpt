---
name: validate_paper
description: Standardizes the end-to-end preparation, multi-agent drafting, adversarial peer-review auditing, and rigorous pre-submission validation of high-impact scientific manuscripts (Q1 / IEEE / ACM / Nature / Elsevier / Springer standard). Deploys an 8+1 subagent architecture (Literature, Methods, Results, Manuscript Writer, Discussion, Citation Verifier, Statistical Reviewer, Scientific Editor, and Orchestrator) enforcing an inverted evidence-first workflow, strict anti-AI slop conventions, single-source-of-truth empirical traceability, and a 4-tier triage matrix (Blocking, High, Medium, Low).
---

# Scientific Manuscript Validation & Multi-Agent Authoring System (`validate_paper`)

## 1. Foundational Philosophy & Architecture

Generating a high-impact scientific manuscript (Q1 / top-tier conference / core journal standard) cannot be treated as a single prompt-and-response task. Monolithic LLM generation inevitably produces:
- **Hallucinated or misattributed citations** (plausible references with fabricated DOIs or claims not supported by the original text).
- **Cosmetic data drift** (subtly altered effect sizes, rounded p-values, or imaginary sample subsets).
- **Post-hoc rationalization** (generating arguments first, then hunting down citations to retroactively justify them).
- **Formulaic AI slop** (telltale vocabulary, overused transitional phrases, em-dash insertions, and bloated hedging).
- **Overclaiming inferential boundaries** (equating correlation with causation, treating behavioral model output as cognitive internal state representations, or suppressing subgroup variance under pooled aggregates).

To prevent these failure modes, `validate_paper` organizes scientific preparation, drafting, and auditing into an **Inverted Multi-Agent Pipeline (8 Specialized Subagents + 1 Orchestrator)** where evidence, methodology, and results are verified and locked **before** prose generation begins, followed by an independent adversarial review board.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           RESEARCH DOSSIER (INPUTS)                         │
│   Study Protocol │ Raw/Processed Data │ SAP │ R/Python Output │ Guidelines │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
▼ PHASE 1: PRE-WRITING AUDIT & INPUT STANDARDIZATION (Groundwork)
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
│   Literature Agent   │  │    Methods Agent     │  │    Results Agent     │
│ (PubMed/DOI, Evidence│  │ (Protocol, Design,   │  │ (SSOT Table, R/Py    │
│  Matrix, Gap Search) │  │  SAP vs Run Audit)   │  │  Consistency, No Mod)│
└──────────┬───────────┘  └──────────┬───────────┘  └──────────┬───────────┘
           │                         │                         │
           └─────────────────────────┼─────────────────────────┘
                                     │
                     [ SOVEREIGN HUMAN GATEWAY ]
              Author reviews and signs off on Inputs & SSOT
                                     │
▼ PHASE 2: DIRECTED MANUSCRIPT DRAFTING (Controlled Generation)
┌─────────────────────────────────────────────────────────────────────────────┐
│                             Orchestrator Agent                              │
│         (Dispatches tasks, manages dependency graph, enforces scope)        │
└──────────────────────┬───────────────────────────────┬──────────────────────┘
                       │                               │
        ┌──────────────┴──────────────┐ ┌──────────────┴──────────────┐
        │   Manuscript Writer Agent   │ │      Discussion Agent       │
        │ (Intro, Methods, Results:   │ │ (Findings vs Matrix, Theory,│
        │  100% Traceable to SSOT)    │ │  Limitations, No Hyp-as-Fact│
        └──────────────┬──────────────┘ └──────────────┬──────────────┘
                       │                               │
                       └───────────────┬───────────────┘
                                       │
▼ PHASE 3: INDEPENDENT ADVERSARIAL AUDIT BOARD (Post-Writing Defense)
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
│  Citation Verifier   │  │ Statistical Reviewer │  │  Scientific Editor   │
│ (DOI/PMID Cross-Check│  │ (CI, Power, Clustered│  │ (Anti-Slop, PRISMA/  │
│  & Text Support)     │  │  Data, Entropy Bounds│  │  STROBE, Style Guide)│
└──────────┬───────────┘  └──────────┬───────────┘  └──────────┬───────────┘
           │                         │                         │
           └─────────────────────────┼─────────────────────────┘
                                     │
▼ PHASE 4: SYNTHESIS, CONFLICT RESOLUTION & TRIAGE
┌─────────────────────────────────────────────────────────────────────────────┐
│                             Orchestrator Agent                              │
│       - Consolidates all audits into Prioritized Action Plan (B/H/M/L)       │
│       - Flags agent-to-agent contradictions                                  │
│       - Presents actionable decision matrix to Human Author                  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Standard Workspace Directory Structure

Before executing any agent, ensure the research project adheres to the standardized directory layout:

```text
paper-project/
├── 00_guidelines/
│   ├── author_guidelines.pdf          # Target journal submission requirements
│   └── reporting_checklist.pdf        # STROBE, PRISMA 2020, CONSORT, ARRIVE, etc.
├── 01_protocol/
│   ├── study_protocol.md              # Preregistration / Research proposal
│   └── statistical_analysis_plan.md   # Statistical Analysis Plan (SAP)
├── 02_data/
│   ├── raw/                           # Immutable raw benchmark or clinical data
│   ├── processed/                     # Cleaned, standardized tabular files
│   └── environment_lockfile.txt       # Docker hashes, git commit SHA, requirements.txt
├── 03_analysis/
│   ├── scripts/                       # R, Python, Stata execution scripts
│   ├── logs/                          # Terminal stdout/stderr, container logs
│   └── tables_figures/                # Raw outputs, CSV tables, vector graphics
├── 04_evidence/
│   ├── literature_search_string.txt   # Exact reproducible query strings with dates
│   ├── literature_matrix.csv          # Verified evidence matrix (PMID, DOI, Findings)
│   └── standardized_results_ssot.json # Locked Single Source of Truth for all numbers
├── 05_manuscript/
│   ├── 01_introduction.md
│   ├── 02_methods.md
│   ├── 03_results.md
│   ├── 04_discussion.md
│   └── 05_threats_to_validity.md
└── 06_audit/
    ├── literature_agent_report.md
    ├── methods_agent_report.md
    ├── results_agent_report.md
    ├── citation_verifier_report.md
    ├── statistical_reviewer_report.md
    ├── scientific_editor_report.md
    └── MASTER_AUDIT_TRACKER.md
```

---

## 3. Subagent Specifications & Operating Charters

### 3.1. Phase 1: Pre-Writing Groundwork Agents

#### Subagent 1: Literature Agent
- **Mission**: Exhaustive literature synthesis, research gap formulation, and evidence matrix construction.
- **Strict Prohibitions**:
  - Never invent or impute a reference. Every source must have an authenticated PMID, DOI, or permanent archive link (e.g., Semantic Scholar Corpus ID, arXiv ID).
  - Never summarize a paper without quoting or referencing the exact finding.
- **Workflow**:
  1. Parse `04_evidence/literature_search_string.txt`. Verify database coverage (PubMed/MEDLINE, ACM DL, IEEE Xplore, Scopus, Google Scholar).
  2. Record exact search date, total hits, deduplication counts, and explicit inclusion/exclusion reasons according to PRISMA 2020 guidelines.
  3. Extract core findings into `04_evidence/literature_matrix.csv` with fields:
     `[ID, Authors, Year, Title, Journal/Conference, DOI/PMID, Study Design, Sample Size, Key Metric/Finding, Alignment/Conflict with Our Study]`.
  4. Formulate the explicit **Research Gap Statement** following the SCQA framework (Situation, Complication, Question, Answer).

#### Subagent 2: Methods Agent
- **Mission**: Cross-audit the study design, sampling frame, operational variable definitions, and Statistical Analysis Plan (SAP) against the actual execution logs.
- **Strict Prohibitions**:
  - Never accept retrospective adjustments to study design without flagging them as post-hoc departures.
  - Never allow ambiguous denominators or unconstrained sampling pools.
- **Workflow**:
  1. Compare `01_protocol/study_protocol.md` with `01_protocol/statistical_analysis_plan.md` and `03_analysis/scripts/`.
  2. Verify:
     - **Sampling Integrity**: Is the sample size ($N$) locked? Are strata, clusters, and sampling seeds explicitly fixed?
     - **Operational Definitions**: Are constructs measured with validated or standard metrics?
     - **Failure / Exception Taxonomy**: Are pipeline failures, timeouts, rate limits, and unparseable outputs classified with a closed categorical taxonomy rather than ad-hoc imputations?
     - **Protocol Deviations**: Highlight discrepancies between planned execution and actual execution logs.

#### Subagent 3: Results Agent
- **Mission**: Verify statistical calculations from raw execution scripts/logs and create the **Single Source of Truth (SSOT)** dataset for the paper.
- **Strict Prohibitions**:
  - **ZERO MODIFICATION POLICY**: Never round numbers, alter effect sizes, fabricate missing trials, or tweak figures for cosmetic appeal.
  - Reject any downstream manuscript drafting if statistical logs show unhandled test failures or unstable execution baselines.
- **Workflow**:
  1. Ingest output logs from `03_analysis/scripts/` (e.g., R `.Rout`, Python Jupyter outputs, Docker test runner stdout).
  2. Recompute or cross-check every point estimate, standard error, 95% Confidence Interval, test statistic (e.g., $\chi^2$, $t$, $F$, $Z$, $\kappa$, entropy $H$), and exact $p$-value.
  3. Generate `04_evidence/standardized_results_ssot.json`. Format:
     ```json
     {
       "metric_id": "RQ1_KAPPA_LIGHT",
       "construct": "Run-to-run inter-trial consistency",
       "estimator": "Light's Kappa",
       "value": 0.642,
       "ci_95": [0.581, 0.703],
       "ci_type": "BCa bootstrap (B=10000 resamples clustered by repository)",
       "p_value": "< 0.001",
       "sample_denominator": 2000,
       "planned_calls": 2000,
       "valid_calls": 1988,
       "failed_calls": 12,
       "failure_breakdown": {"timeout": 4, "parse": 8, "api": 0}
     }
     ```

---

### 3.2. Human Gateway Checkpoint (Pre-Writing Sign-Off)

> [!CRITICAL]
> The Orchestrator **must halt** after Phase 1. Manuscript generation does NOT begin until the human author signs off on:
> 1. Complete verification of `literature_matrix.csv`.
> 2. Protocol fidelity report with zero unhandled discrepancies.
> 3. Frozen `standardized_results_ssot.json`.

---

### 3.3. Phase 2: Directed Manuscript Drafting Agents

#### Subagent 4: Manuscript Writer Agent
- **Mission**: Draft the Introduction, Methods, and Results sections based strictly on the approved dossier.
- **Rules of Engagement**:
  - **100% Traceability**: Every empirical value inserted into the Results must match `standardized_results_ssot.json` to the exact digit.
  - Every contextual citation in the Introduction and Methods must reference a specific entry in `literature_matrix.csv`.
  - Prohibit speculation or interpretation in the Results section (Results states *what happened*; Discussion states *what it means*).
  - Explicitly report sample denominators, test names, degrees of freedom, and confidence intervals for every reported test.

#### Subagent 5: Discussion Agent
- **Mission**: Synthesize findings, compare results against the literature matrix, analyze explanatory hypotheses, delineate practical implications, and articulate rigorous threats to validity.
- **Rules of Engagement**:
  - **Empirical Evidence vs. Speculative Hypothesis Boundary**: Explicitly distinguish observed phenomena from unverified internal mechanisms. (e.g., If measuring LLM code decisions, never assert the model forms "true cognitive execution representations" unless internal probing was experimentally conducted; frame it as "observable verdict consistency under static prompt constraints").
  - **Literature Confrontation**: For every main finding, highlight both converging and conflicting studies from `literature_matrix.csv`.
  - **Comprehensive Validity Matrix**: Must structure limitations across four classic dimensions:
    1. *Construct Validity*: Are the chosen metrics measuring what they claim to measure?
    2. *Internal Validity*: Could confounding variables, instrumentation flakiness, or context truncation account for the findings?
    3. *External Validity*: To what degree do results generalize beyond the tested benchmark, languages, or model versions?
    4. *Conclusion Validity*: Were statistical assumptions satisfied (e.g., non-independent clustered data, power limits, multiple hypothesis testing corrections)?

---

### 3.4. Phase 3: Adversarial Independent Audit Board

The three audit agents operate independently from the drafting agents. They do not edit text; they inspect, critique, stress-test, and flag errors.

#### Subagent 6: Citation Verifier Agent
- **Audit Mandate**:
  1. **Existence Verification**: Check every DOI and PMID via Crossref / PubMed API or database lookup. Flag dead links or non-existent papers.
  2. **Contextual Fidelity (Anti-Hallucination)**: Check whether the cited paper actually supports the sentence asserting it. Flag cases where a paper is cited for a claim contrary to its findings or outside its scope.
  3. **Attribution Accuracy**: Verify publication year, venue, author names, and volume/page metadata.

#### Subagent 7: Statistical Reviewer Agent
- **Audit Mandate**:
  1. **Inferential Consistency**: Check that reported statistics ($p$-values, degrees of freedom, test statistics) are internally consistent (e.g., Grim/Statcheck validation).
  2. **Effect Sizes & CIs**: Verify that point estimates are accompanied by standard deviations or 95% Confidence Intervals.
  3. **Data Clustering & Independence**: Verify whether clustered data (e.g., multiple test instances belonging to the same software repository, hospital, or subject) were inappropriately modeled as independent, inflating Type I error. Enforce cluster-robust standard errors or cluster-bootstrap permutations.
  4. **Boundary & Threshold Checking**: Verify analytical bounds (e.g., Shannon entropy bounds for $K$ discrete trials, power calculations, equivalence testing TOST bounds).
  5. **Denominator Accounting**: Ensure all percentages state their true denominator, accounting for excluded, timed-out, or malformed data points.

#### Subagent 8: Scientific Editor Agent
- **Audit Mandate**:
  1. **Anti-AI Slop Enforcement**: Run the strict Academic Anti-Slop Lexicon and Syntax Filter (Section 5). Strip empty connectors, formulaic hedging, decorative punctuation, and corporate buzzwords.
  2. **Reporting Guideline Compliance**: Verify adherence to standard checklists (e.g., PRISMA 2020 flow items, STROBE cohort items, IEEE experimental guidelines).
  3. **Tense and Voice Consistency**: Ensure past tense for completed experiments, present tense for established general knowledge, and conditional tense for future work.
  4. **Tone & Objectivity**: Eliminate self-congratulatory adjectives ("groundbreaking", "novel paradigm", "revolutionary", "seamless", "crucial", "robust"). Replace with quantifiable operational descriptions.

---

### 3.5. Phase 4: Synthesis & Prioritized Triage (Orchestrator)

The Orchestrator Agent collates all findings from Subagents 6, 7, and 8, eliminates redundancies, resolves conflicting advice between reviewers, and produces the **Master Audit Tracker Table** organized into 4 priority levels:

| Priority | Definition | Action Required |
| :--- | :--- | :--- |
| **Blocking** | Fatal methodological error, fabricated/unsupported citation, fake results in proposal, or mathematical invalidity that invalidates the main claims. | Must be fixed before submission or internal defense; halts further processing. |
| **High** | Substantial threat to internal/external validity, clustered dependency ignored, unconstrained sampling, missing sensitivity analysis, or severe overclaiming. | Requires substantive manuscript restructuring, additional analysis, or explicit claim narrowing. |
| **Medium** | Incomplete data availability declaration, ambiguous model snapshot version, missing reporting checklist item, or internal text inconsistency. | Must be rectified during revision; will draw reviewer criticism if neglected. |
| **Low** | Stylistic refinement, minor grammar improvement, or typography alignment. | Polish for publication readiness. |

---

## 4. Master Peer-Review Fatal Flaw Catalog & Prevention Playbook

Based on real-world Q1 / IEEE / ACM peer review panel audits, the validation system must automatically test for and remediate the following 18 critical flaws:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                   Q1 PEER REVIEW FATAL FLAW TAXONOMY                        │
├─────────────────────────────────────────────────────────────────────────────┤
│ [FLAW-01] Formulaic AI Slop & High Detectability Score                      │
│ [FLAW-02] Ambiguous Failure Taxonomy & Post-Hoc Data Imputation            │
│ [FLAW-03] Flaky Ground Truth & Unverified Execution Baseline                │
│ [FLAW-04] Partial Context Bias & Silent Token Truncation                    │
│ [FLAW-05] Insufficient Trials & High-Variance Point Estimates               │
│ [FLAW-06] Mathematically Invalid Threshold Interpretations                  │
│ [FLAW-07] Clustered Sampling Unit Violation (Uncorrected Dependence)        │
│ [FLAW-08] Routine Recombination Masked as Fundamental Novelty               │
│ [FLAW-09] Unclassified Equivalent or Dead Mutants / Ground Truth Noise      │
│ [FLAW-10] Pooled Aggregation Masking Subgroup Failure                       │
│ [FLAW-11] Phantom Practical Benefits & Unmeasured Cost/Latency Claims       │
│ [FLAW-12] Proposal Posing as Completed Empirical Study                      │
│ [FLAW-13] Non-Reproducible Systematic Literature Screening (PRISMA Failure) │
│ [FLAW-14] Inconsistent Hypothesis Statements & Mismatched Test Statistics   │
│ [FLAW-15] Unlocked Sampling Frames & Post-Hoc Sample Optimization           │
│ [FLAW-16] Missing Empirical Deliverables in Section Results                 │
│ [FLAW-17] Superficially Dismissed Threats to Validity                       │
│ [FLAW-18] Cognitive Overclaiming from Black-Box Behavioral Observations     │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Detailed Remediation Protocols:

#### [FLAW-01] Formulaic AI Slop & High Detectability Score
- **Symptom**: Em-dashes (`—`) used as conversational pauses; filler adverbs (`Furthermore`, `Moreover`, `Additionally`); buzzwords (`seamless`, `comprehensive`, `leverage`, `crucial`, `robust`, `paradigm`).
- **Remediation**: Strip buzzwords. Replace em-dashes with standard commas, colons, or clean split sentences. Replace adverbs with direct logical dependencies (`Because [X], [Y] happened; in contrast, [Z]...`).

#### [FLAW-02] Ambiguous Failure Taxonomy & Post-Hoc Data Imputation
- **Symptom**: Unparseable responses or API timeouts are dropped silently, imputed via ad-hoc regex, or classified as substantive experimental results.
- **Remediation**: Lock the analytical denominator to all planned calls ($N \times K$). Formally report a closed 5-category failure taxonomy:
  1. `fail_type: api` (network, HTTP 429/529, endpoint dropouts).
  2. `fail_type: parse` (malformed JSON, truncated tokens).
  3. `fail_type: harness` (execution container crashed or hung).
  4. `fail_type: timeout` (execution exceeded hard cutoff).
  5. `fail_type: classification_error` (valid model response that disagreed with ground truth).
  Conduct sensitivity analysis: (a) intention-to-evaluate (all technical failures counted as incorrect), and (b) complete-case paired subset.

#### [FLAW-03] Flaky Ground Truth & Unverified Execution Baseline
- **Symptom**: Calling automated execution output "immutable ground truth" without verifying test repeatability or environment determinism.
- **Remediation**: Document the exact Docker image SHA-256 hash, commit revision, test runner flags, and timeout rules. Run test suites multiple times ($R \ge 3$) to isolate flaky tests. Classify ground truth stability and report sensitivity with flaky instances excluded.

#### [FLAW-04] Partial Context Bias & Silent Token Truncation
- **Symptom**: Passing only isolated diffs or truncated files to a model, then claiming the experiment evaluates static program comprehension.
- **Remediation**: Either explicitly rename the construct to "Partial-Context Code Diff Reasoning" or evaluate an experimental branch with full call-graph dependency context. Report the exact token truncation count and percentage of truncated instances.

#### [FLAW-05] Insufficient Trials & High-Variance Point Estimates
- **Symptom**: Using $K = 5$ trials on non-deterministic LLMs and drawing decisive conclusions about run-to-run consistency.
- **Remediation**: Increase trial count ($K \ge 10$) or calculate and report exact binomial confidence intervals for trial flakiness. Explicitly scope lower-$K$ evaluations as pilot screening.

#### [FLAW-06] Mathematically Invalid Threshold Interpretations
- **Symptom**: Claiming an average entropy threshold $\bar{H} < 0.50$ bit implies at least 4/5 agreement across runs (For binary outcomes with $K=5$, 4/5 agreement yields $H \approx 0.722$ bit; only 5/5 yields $H = 0$).
- **Remediation**: Tabulate all discrete feasible values for the given trial count. Provide a full distribution table of agreement profiles rather than a single misleading threshold.

#### [FLAW-07] Clustered Sampling Unit Violation (Uncorrected Dependence)
- **Symptom**: Running standard independent permutation tests or standard bootstrap resampling across data points drawn from a small number of repositories, projects, or clusters.
- **Remediation**: Define the cluster level (e.g., repository ID). Implement cluster-robust permutation tests or cluster-level BCa bootstrap resampling. Report sensitivity to leave-one-cluster-out jackknife testing.

#### [FLAW-08] Routine Recombination Masked as Fundamental Novelty
- **Symptom**: Combining existing benchmark [A], existing metric [B], and existing prompt style [C], then claiming a "fundamental discovery."
- **Remediation**: Provide a direct comparative baseline matrix explicitly detailing Prior Work vs. Our Study across task, input payload, ground-truth verification, repeated trials, bias metrics, and primary outcome. Frame the study honestly as a "systematic cross-benchmark empirical replication and stress test" unless a genuinely novel method is introduced.

#### [FLAW-09] Unclassified Equivalent or Dead Mutants / Ground Truth Noise
- **Symptom**: In mutation or fault benchmarks, assuming every survived mutant is a test suite deficiency without accounting for semantically equivalent mutants or unreachable code.
- **Remediation**: Subclassify survived instances: (1) unreachable, (2) reached but uninfected, (3) infected but unpropagated, and (4) potentially equivalent. Manually audit a stratified sample to bound the semantic noise.

#### [FLAW-10] Pooled Aggregation Masking Subgroup Failure
- **Symptom**: Reporting high overall accuracy or stability across a multi-language or multi-domain dataset when individual subsets fail completely.
- **Remediation**: Disaggregate all primary metrics by language, domain, and operator group. For any subgroup with $n < 30$, explicitly state the small-sample warning and prohibit sweeping cross-domain generalizations.

#### [FLAW-11] Phantom Practical Benefits & Unmeasured Cost/Latency Claims
- **Symptom**: Claiming an approach "drastically reduces CI/CD infrastructure overhead" without measuring wall-clock time, GPU/API dollar cost, or false-negative fallout.
- **Remediation**: Either eliminate unsubstantiated efficiency claims or provide a formal break-even analysis calculating execution latency, token expenditure, and error cost trade-offs.

#### [FLAW-12] Proposal Posing as Completed Empirical Study
- **Symptom**: Using completed past tense ("Our findings delineate operational thresholds...") in a research proposal or draft before full data collection.
- **Remediation**: Enforce strict future tense for planned pipelines ("The planned experiment will measure..."). Include explicit disclaimers: *"No empirical conclusions are drawn prior to full pipeline execution."*

#### [FLAW-13] Non-Reproducible Systematic Literature Screening (PRISMA Failure)
- **Symptom**: Claiming a PRISMA literature review without providing exact database query strings, query dates, hit counts, or screening exclusion criteria.
- **Remediation**: Provide the verbatim search queries for each database, exact query execution dates, deduplication numbers, full-text screening exclusion counts, and inter-rater screening agreement ($\kappa$).

#### [FLAW-14] Inconsistent Hypothesis Statements & Mismatched Test Statistics
- **Symptom**: Stating $H_0$ for difference in consistency ($\Delta \kappa = 0$), but evaluating it with an exploratory descriptive tool or mismatched test statistic.
- **Remediation**: For every research question, specify: Primary Estimand, Null Hypothesis ($H_0$), Alternative Hypothesis ($H_1$), Test Statistic, Resampling Unit, Alpha Level, and Pre-specified Equivalence Margin ($\pm \Delta_{equiv}$ for TOST).

#### [FLAW-15] Unlocked Sampling Frames & Post-Hoc Sample Optimization
- **Symptom**: "Repository lists will be finalized after pilot testing" — opening the door to p-hacking or dataset cherry-picking.
- **Remediation**: Pre-register and freeze the exact sampling frame, allocation matrix, random seeds, and inclusion criteria before running experimental pipelines.

#### [FLAW-16] Missing Empirical Deliverables in Section Results
- **Symptom**: The Results section presents narrative expectations or high-level summaries without reporting raw confusion matrices, standard errors, and exact test results.
- **Remediation**: Every reported research question must have an accompanying structured summary table reporting $N$, point estimates, 95% CIs, exact $p$-values, effect sizes, and complete confusion matrices.

#### [FLAW-17] Superficially Dismissed Threats to Validity
- **Symptom**: Listing API rate limits (HTTP 429) as the sole "threats to validity."
- **Remediation**: Replace technical hurdles with substantive methodological threats across Construct, Internal, External, and Conclusion Validity, detailing specific mitigation mechanisms for each.

#### [FLAW-18] Cognitive Overclaiming from Black-Box Behavioral Observations
- **Symptom**: Asserting an LLM "understands program state," "builds mental models," or "possesses semantic representations" based merely on its input-output classification text.
- **Remediation**: Restrict claims to observable behavioral outputs under static prompt conditions. Reframe cognitive assertions into descriptive behavioral characterizations.

---

## 5. Academic Anti-Slop Lexicon & Writing Rules

High-impact journals immediately discount manuscripts exhibiting generic LLM prose patterns. The Scientific Editor and Manuscript Writer subagents must strictly adhere to the following rules:

### 5.1. Banned Vocabulary & Academic Replacements

| Banned LLM Cliché | Permitted Academic Replacement |
| :--- | :--- |
| `delve / delving` | investigate, examine, analyze, inspect |
| `testament to` | evidence of, indicates that, demonstrates |
| `tapestry / rich tapestry` | configuration, array, interaction, distribution |
| `seamless / seamlessly` | integrated, automated, direct, without manual reconfiguration |
| `leverage / leveraging` | utilize, apply, deploy, employ, use |
| `comprehensive` | systematic, exhaustive, 12-item, across all 4 databases |
| `crucial / pivotal / paramount` | necessary, critical, essential (or state the measured risk) |
| `game-changer / revolution` | significant improvement, measurable divergence |
| `robust` (unless mathematically defined) | error-tolerant, validated, stable across 10 iterations |
| `foster / fostering` | promote, enable, support |
| `notably / interestingly` | specifically, observed across, [omit entirely] |
| `moreover / furthermore / additionally` | because, conversely, in contrast, [split into direct sentences] |

### 5.2. Structural Anti-Slop Constraints
1. **Em-Dashes Ban**: Strictly limit em-dashes (`—`). Use commas, parentheses, colons, or split into two coherent sentences.
2. **No Trailing Promotional Summaries**: Never conclude an empirical section with self-praise ("*This remarkable outcome underscores the unprecedented potential of...*"). End with the measured metric and its direct interpretation.
3. **No Unanchored Superlatives**: Banned: *"Mutation testing is the gold standard incurring massive overhead."* Required: *"Prior work reports that dynamic test execution consumes up to 70% of CI compute cycles [Citations]."*
4. **No Emoji or Visual Gimmicks**: Strictly ban emojis (📌, ⚠️, ❌, ✅, 🚀) in academic manuscripts. Use standard textual tags: `[REQUIRED]`, `[REPLICATED]`, `[FAILED]`.

---

## 6. The Master Audit Tracker Table Schema

The Orchestrator Agent must generate `06_audit/MASTER_AUDIT_TRACKER.md` using the exact schema below, synthesizing all reviewer inputs:

```markdown
# Master Pre-Submission Audit Tracker

| ID | Priority | Auditor | Issue / Risk Description | Required Remediation Action | Verifiable Evidence / Output | Target Section | Re-run Needed? | Owner | Status | Author Response |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B-01 | Blocking | Scientific Editor | AI-detect score exceeds 40%. Contains 14 em-dashes and repeated formulaic connectors. | Rewrite flagged sentences using Section 5 lexicon; re-verify perplexity. | Cleaned manuscript text; AI detect < 15%. | All | No | Author | Pending | |
| B-02 | Blocking | Statistical Reviewer | Proposal Abstract reports "empirical findings" prior to planned benchmark execution. | Convert all empirical assertions to planned future tense; add proposal disclaimer. | Revised Abstract with future-tense estimands. | Abstract | No | Author | Pending | |
| H-01 | High | Statistical Reviewer | Unlocked denominator: 12 parse errors dropped from accuracy calculation. | Fix denominator to planned 2,000 calls. Add intention-to-evaluate and complete-case tables. | Updated Results table with 5-category failure taxonomy. | 4.1 & Results | Yes (Analysis) | Analyst | Pending | |
| H-02 | High | Methods Agent | Flaky Docker execution labels used as ground truth without repeated verification. | Document container image SHA-256; re-execute 30 random mutants 3x to bound test flakiness. | Container stability log in Appendix. | 3.2 Methods | Yes (Docker) | Engineer | Pending | |
| H-03 | High | Discussion Agent | Claiming LLM possesses "internal execution state representations" from black-box output. | Restrict claim to observable input-output verdict consistency under RIP prompt. | Revised Section 5.1 Discussion text. | 5.1 Discussion | No | Author | Pending | |
| M-01 | Medium | Scientific Editor | Target model versions specified only as "gpt-6" and "claude-sonnet" without API snapshot dates. | Record exact snapshot IDs (e.g., `gpt-4o-2024-08-06`) or commit hashes in Methods. | Updated Table 1 with exact API model IDs. | 3.1 Setup | No | Author | Pending | |
| M-02 | Medium | Methods Agent | Missing Data & Code Availability statement. | Add section declaring Zenodo DOI repository, Dockerfile, raw JSONL logs, and lockfiles. | Section "Data and Code Availability" added. | Post-Discussion | No | Author | Pending | |
```

---

## 7. Execution Guide: Step-by-Step Subagent Invocation

When executing this skill within Claude Code, Antigravity, or an agentic terminal, follow this four-phase sequence:

### Step 1: Initialize Workspace & Research Dossier
Ensure all source files are placed in `01_protocol/`, `02_data/`, `03_analysis/`, and `00_guidelines/`.

### Step 2: Run Phase 1 Groundwork Subagents
Spawn the three audit agents in parallel or sequence:

```bash
# Literature Verification
invoke_subagent --TypeName "research" --Role "Literature Agent" \
  --Prompt "Read 01_protocol/study_protocol.md and 04_evidence/literature_search_string.txt. Search PubMed/CrossRef for all related works. Populate 04_evidence/literature_matrix.csv ensuring valid PMIDs/DOIs. Formulate the explicit PRISMA flow and research gap statement. Save output to 06_audit/literature_agent_report.md."

# Methods & SAP Verification
invoke_subagent --TypeName "research" --Role "Methods Agent" \
  --Prompt "Audit 01_protocol/study_protocol.md against 01_protocol/statistical_analysis_plan.md and 03_analysis/scripts/. Check sampling frame, variable definitions, and failure taxonomy. Report any discrepancies or unconstrained parameters in 06_audit/methods_agent_report.md."

# Results SSOT Generation
invoke_subagent --TypeName "self" --Role "Results Agent" \
  --Prompt "Ingest all execution outputs in 03_analysis/. Verify raw statistics, confidence intervals, and test metrics. DO NOT modify or round values. Output the authoritative 04_evidence/standardized_results_ssot.json and audit report in 06_audit/results_agent_report.md."
```

### Step 3: Sovereign Human Gatekeeper Checkpoint
Stop execution. Present the Phase 1 reports to the human researcher. Obtain explicit sign-off on the frozen inputs.

### Step 4: Run Phase 2 Directed Drafting
Once approved, activate the drafting agents:

```bash
# Manuscript Drafting
invoke_subagent --TypeName "self" --Role "Manuscript Writer" \
  --Prompt "Draft 05_manuscript/01_introduction.md, 02_methods.md, and 03_results.md based strictly on 04_evidence/standardized_results_ssot.json, literature_matrix.csv, and study_protocol.md. Every number must match the SSOT exactly. Follow anti-slop guidelines."

# Discussion Drafting
invoke_subagent --TypeName "self" --Role "Discussion Agent" \
  --Prompt "Draft 05_manuscript/04_discussion.md and 05_threats_to_validity.md. Confront findings with literature_matrix.csv. Delineate construct, internal, external, and conclusion validity. Strictly separate empirical findings from speculative hypotheses."
```

### Step 5: Run Phase 3 Independent Adversarial Audit Board
Spawn the three independent reviewers:

```bash
# Citation Audit
invoke_subagent --TypeName "research" --Role "Citation Verifier" \
  --Prompt "Audit every reference in 05_manuscript/. Verify DOI/PMID existence, publication metadata, and contextual fidelity. Flag unsupported citations in 06_audit/citation_verifier_report.md."

# Statistical Audit
invoke_subagent --TypeName "self" --Role "Statistical Reviewer" \
  --Prompt "Audit all statistical claims in 05_manuscript/. Check effect sizes, CIs, degrees of freedom, clustered sampling assumptions, and denominator accounting. Output audit report to 06_audit/statistical_reviewer_report.md."

# Scientific Editing & Anti-Slop
invoke_subagent --TypeName "self" --Role "Scientific Editor" \
  --Prompt "Audit 05_manuscript/ against author guidelines and anti-AI slop standards. Flag em-dashes, overused adverbs, buzzwords, and guideline non-compliance in 06_audit/scientific_editor_report.md."
```

### Step 6: Collate Master Audit Tracker & Final Polish
Activate the Orchestrator to merge all findings into `06_audit/MASTER_AUDIT_TRACKER.md`. Present the prioritized decision matrix to the human author for revision sign-off.

---

## 8. Summary Checklist Before Final Manuscript Submission

- [ ] **Literature & PRISMA**: All references verified with active DOIs/PMIDs; exact search queries and screening flow documented.
- [ ] **Single Source of Truth**: 100% of figures, tables, and in-text numbers in the manuscript match `standardized_results_ssot.json` to the exact digit.
- [ ] **Denominator Integrity**: Every percentage and metric has an explicit denominator; all technical drops, timeouts, and parse failures are reported under a formal 5-part taxonomy.
- [ ] **Clustered Data Correction**: Clustered dependencies (e.g., repository or clinic) are modeled via cluster-robust estimators or cluster permutations.
- [ ] **Anti-AI Slop Scrub**: AI detectability is under 15%; zero em-dashes (`—`) used as casual pauses; banned clichés (`delve`, `seamless`, `leverage`, `comprehensive`, `furthermore`) eliminated.
- [ ] **Validity Matrix**: Explicit threats to validity articulated across Construct, Internal, External, and Conclusion Validity.
- [ ] **No Cognitive Overclaiming**: Black-box behavioral findings are described as observable input-output phenomena, not internal cognitive state representations.
- [ ] **Reproducibility Artifact**: Public repository / Zenodo archive prepared with Dockerfile, environment lockfiles, execution scripts, raw logs, and SHA-256 hashes.
- [ ] **Sovereign Author Sign-Off**: All Blocking and High issues resolved and approved by the lead researcher.
