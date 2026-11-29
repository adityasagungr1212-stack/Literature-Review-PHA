# PHA Systematic Literature Review

This repository documents the computational workflow, screening procedures, and final analysis of a Systematic Literature Review (SLR) on microbial polyhydroxyalkanoate (PHA) and polyhydroxybutyrate (PHB) production, with particular emphasis on artificial intelligence and machine learning (AI/ML), techno-economic analysis (TEA), and life cycle assessment (LCA).

The repository provides a transparent and reproducible record of the literature identification, data processing, screening, and final reporting procedures, including PRISMA 2020 documentation.

## 1. Research Background and Objectives

Polyhydroxyalkanoates (PHAs) are biodegradable biopolymers produced by various microorganisms, including bacteria, microalgae, cyanobacteria, fungi, and yeast. Despite their potential as sustainable alternatives to conventional petroleum-based plastics, microbial PHA production still faces challenges related to production efficiency, cultivation conditions, feedstock utilization, process optimization, and economic feasibility.

Recent developments in artificial intelligence (AI), machine learning (ML), techno-economic analysis (TEA), and life cycle assessment (LCA) offer opportunities to improve microbial PHA production processes and evaluate their technical, economic, and environmental performance.

However, the available literature is distributed across different microbial platforms, production strategies, optimization approaches, and assessment methodologies.

Therefore, this systematic literature review aims to:

1. Examine microbial platforms and their biosynthetic potential for PHA/PHB production.
2. Identify the cultivation, operational, and metabolic factors influencing PHA/PHB accumulation.
3. Evaluate the applications of AI/ML for prediction, optimization, and process analysis in microbial PHA/PHB production.
4. Examine the integration of AI/ML with TEA and LCA approaches.
5. Identify research gaps, technological limitations, and future research opportunities toward sustainable and scalable PHA/PHB production.

## 2. Research Questions

This review addresses the following research questions:

- **RQ1:** What microbial platforms are used for PHA/PHB production, and what are their respective biosynthetic characteristics, advantages, and limitations?
- **RQ2:** Which cultivation conditions, operational parameters, and metabolic factors influence microbial PHA/PHB production and accumulation?
- **RQ3:** How are AI and ML applied to predict, optimize, and improve microbial PHA/PHB production?
- **RQ4:** What types of data, input variables, algorithms, and modeling strategies are used in AI/ML-based microbial PHA/PHB research?
- **RQ5:** How are techno-economic analysis (TEA) and life cycle assessment (LCA) applied to evaluate the economic and environmental performance of microbial PHA/PHB production?
- **RQ6:** What are the major research gaps, technological challenges, and future opportunities for integrating AI/ML, TEA, and LCA into microbial PHA/PHB production?

## 3. Database and Search Strategy

### 3.1 Literature Database

- **Database:** Scopus
- **Data format:** Scopus CSV exports
- **Search sets:** S1, S2, and S3

The literature search was conducted using three complementary search strategies to identify publications relevant to microbial PHA/PHB production, AI/ML applications, and TEA/LCA assessment.

The overall search concept was:

**PHA/PHB AND Microbial AND (AI/ML OR TEA/LCA)**

The three search sets were processed and evaluated through the automated screening workflow.

### 3.2 Search Strategy Documentation

The exact Scopus search strings, search dates, and applied database filters should be documented below.

| Search set | Search focus | Exact search string |
|---|---|---|
| S1 | [Insert search focus] | [Insert exact Scopus search string] |
| S2 | [Insert search focus] | [Insert exact Scopus search string] |
| S3 | [Insert search focus] | [Insert exact Scopus search string] |

- **Search date:** [Insert search date]
- **Publication period:** [Insert applied publication-year range, if any]
- **Document types:** [Insert applied document-type filters, if any]
- **Language restrictions:** [Insert language restrictions, if any]

## 4. Inclusion and Exclusion Criteria

### 4.1 Inclusion Criteria

Studies were considered relevant when they addressed the following aspects:

1. Microorganism-based PHA/PHB production, including bacterial, microalgal, cyanobacterial, fungal, or yeast platforms.
2. PHA/PHB biosynthesis, accumulation, production conditions, or process optimization.
3. AI/ML applications relevant to microbial PHA/PHB production, including prediction, modeling, optimization, and data-driven analysis.
4. TEA and/or LCA applications for evaluating microbial PHA/PHB production.
5. Publications providing relevant information for at least one of the defined research questions.

Both research articles and review articles may be considered, provided that they satisfy the research scope and relevance criteria.

### 4.2 Exclusion Criteria

Records were excluded when they:

1. Were unrelated to PHA/PHB production.
2. Did not involve microbial production or a relevant microbial platform.
3. Focused exclusively on unrelated polymers or materials.
4. Did not address any relevant aspect of the defined research questions.
5. Were outside the established research scope after human screening.

The final inclusion or exclusion decision was determined through human assessment rather than relying solely on automated screening.

## 5. Repository Structure

```text
PHA-Systematic-Literature-Review/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── Coding_1/
│   ├── Scripts/
│   │   └── Coding_1.py
│   └── Outputs/
│       └── Coding_1_Output.xlsx
│
├── Coding_2/
│   ├── Scripts/
│   │   └── Coding_2.py
│   └── Outputs/
│       └── Coding_2_Output.xlsx
│
└── Coding_3/
    ├── Scripts/
    │   └── Coding_3.py
    │
    ├── Final_Analysis/
    │   ├── Final_Included_Papers.xlsx
    │   └── Literature_Analysis.xlsx
    │
    └── PRISMA_2020/
        ├── PRISMA_2020.xlsx
        └── PRISMA_Flow_Diagram.png
```

## 6. Computational Workflow: Coding 1–3

The systematic review workflow consists of three main computational stages.

### 6.1 Coding 1 — Initial Data Processing

Coding 1 processes the original Scopus CSV exports obtained from search sets S1, S2, and S3.

The main operations include:

- Importing and consolidating Scopus bibliographic records.
- Standardizing bibliographic information.
- Identifying and handling duplicate records.
- Organizing search-set provenance.
- Preparing structured datasets for subsequent screening.

**Output:** A structured dataset containing the processed literature records.

### 6.2 Coding 2 — Automated and Human Screening

Coding 2 performs automated screening based on the intersection of the three search sets, followed by human screening.

The automated screening identifies records present in all three search sets:

**S1 ∩ S2 ∩ S3**

Records that do not satisfy the three-set intersection are excluded at this automated stage.

The remaining records are then evaluated through human screening using the following decisions:

- **Include:** Relevant to the scope of the systematic review.
- **Exclude:** Does not satisfy the established inclusion criteria.
- **Uncertain:** Requires further assessment before a final decision.

Both research articles and review articles are assessed according to their relevance rather than being separated into independent datasets.

**Output:** A screened dataset containing automated screening results, human decisions, exclusion information, and reviewer notes.

### 6.3 Coding 3 — Final Analysis and PRISMA 2020

Coding 3 performs the final analysis using the human-screened literature dataset.

The main operations include:

- Preparing the final included-paper dataset.
- Classifying publications according to the research questions.
- Categorizing studies based on AI/ML and TEA/LCA relevance.
- Summarizing research trends and methodological approaches.
- Generating final screening statistics and PRISMA 2020 documentation.

The literature classification includes:

1. AI/ML-only studies.
2. TEA/LCA-only studies.
3. Integrated AI/ML–TEA/LCA studies.

The final PRISMA 2020 documentation is maintained as part of Coding 3, including the corresponding Excel report and flow diagram.

**Output:** Final included papers, literature analysis, research-question summaries, and PRISMA 2020 documentation.

## 7. Software and Computational Environment

The computational workflow was developed using Python.

- **Programming language:** Python
- **Python version:** [Insert Python version]
- **Development environment:** Visual Studio Code
- **Environment management:** Anaconda / Conda
- **Dependency list:** `requirements.txt`

The required Python packages are documented in `requirements.txt`. Package versions should be recorded to support reproducibility.

## 8. How to Run the Workflow

Clone or download this repository and install the required dependencies.

```bash
pip install -r requirements.txt
```

Run each computational stage sequentially from the repository's root directory.

**Step 1 — Coding 1**

```bash
python Coding_1/Scripts/Coding_1.py
```

**Step 2 — Coding 2**

```bash
python Coding_2/Scripts/Coding_2.py
```

**Step 3 — Coding 3**

```bash
python Coding_3/Scripts/Coding_3.py
```

Ensure that the required input files are available at the paths specified in each script. Update file paths and configuration settings when necessary.

Human screening decisions must be completed and validated before proceeding to the final analysis.

## 9. Reproducibility and Data Availability

This repository is intended to support transparency, methodological reproducibility, and traceability throughout the systematic literature review process.

The repository includes computational scripts, screening outputs, final literature analysis, and PRISMA 2020 documentation.

The original Scopus exports are not automatically redistributed through this repository. Their inclusion is subject to Scopus terms of use, institutional subscription agreements, and applicable data-sharing restrictions.

Users reproducing the workflow should obtain bibliographic records through their own authorized access to Scopus and apply the documented search strategies.

## 10. Repository Completion Checklist

- [ ] Complete the research background and objectives.
- [ ] Finalize and document all research questions.
- [ ] Add the exact Scopus search strings for S1, S2, and S3.
- [ ] Document search dates and database filters.
- [ ] Finalize inclusion and exclusion criteria.
- [ ] Add the Coding 1 Python script and output.
- [ ] Add the Coding 2 Python script and output.
- [ ] Complete human screening and resolve uncertain records.
- [ ] Add the Coding 3 Python script.
- [ ] Add the final included-paper dataset.
- [ ] Add the final literature analysis.
- [ ] Add the PRISMA 2020 Excel report.
- [ ] Add the PRISMA 2020 flow diagram.
- [ ] Verify Python dependencies and execution paths.
- [ ] Review data-sharing permissions and licensing.
- [ ] Remove temporary files and sensitive information before publication.

## 11. License

[Insert the selected repository license after confirming the rights and permissions of all project contributors and the materials included in the repository.]

Third-party bibliographic records, publisher content, and database exports remain subject to their respective licensing and usage conditions.

---

**Repository:** PHA-Systematic-Literature-Review

**Research field:** Microbial PHA/PHB Production, Artificial Intelligence, Machine Learning, Techno-Economic Analysis, and Life Cycle Assessment.

**Methodological framework:** Systematic Literature Review (SLR) and PRISMA 2020.
