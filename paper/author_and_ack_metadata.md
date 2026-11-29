# Author, Affiliation & Sponsorship Metadata

This metadata document stores the official authorship, institutional affiliations, and grant/sponsorship acknowledgments for the paper submission to **IEEE VLSI TSA 2027**.

---

## 1. Author and Institutional Details

* **Student / Lead Author**: Akshansh (GitHub: `akshansh-05`), Verification Architect & Designer
* **Guiding Professor**: Dr. Rakesh Palisetty
* **Department**: Department of Electrical Engineering, School of Engineering
* **Institution**: Shiv Nadar University (Institution of Eminence Deemed to be University), Greater Noida, Uttar Pradesh, India
* **Laboratory / Facilities**: Advanced VLSI & Embedded Systems Laboratory, Department of Electrical Engineering

---

## 2. Public Codebase & Repository Architecture

To promote scientific reproducibility and industrial adoption, the project is structured as two independent open-source repositories:
1. **RTL Hardware Subsystem**: [`https://github.com/akshansh-05/axi4_rtl`](https://github.com/akshansh-05/axi4_rtl)
   * Contains synthesizable Verilog source for `axi_dma.v`, `axi_dma_rd.v`, `axi_dma_wr.v`.
   * Includes Cadence Genus synthesis scripts (`synth.tcl`), timing constraints (`.sdc`), and gate-level reports.
2. **UVM Verification IP & Test Suite**: [`https://github.com/akshansh-05/axi4_vip`](https://github.com/akshansh-05/axi4_vip)
   * Contains the modular UVM 1800.2 verification suite: `axi_mm_pkg`, `axis_pkg`, `dma_desc_pkg`.
   * Houses the 6-agent subsystem environment (`dma_subsystem_env`), 5-stage algorithmic scoreboard, 12 functional covergroups, and the complete 21-scenario regression Makefile suite.

---

## 2. EDA Tools Access & Sponsorship (C2S-EDA Programme)

* **Programme**: Chips to Startup (C2S) - EDA Programme
* **Funding & Support Agency**: Ministry of Electronics and Information Technology (MeitY), Government of India
* **Central EDA Facility**: Access to Cadence EDA Tool Suite hosted and supported under the national C2S-EDA initiative.
* **Cadence EDA Tools Utilized**:
  1. **Cadence Xcelium Logic Simulator (v20.09)**: Multi-core SystemVerilog simulation and UVM 1800.2 testbench regression execution.
  2. **Cadence Integrated Metrics Center (IMC)**: Unified structural code coverage and functional coverage metric collation and database merging.
  3. **Cadence Genus Synthesis Solution (v20.11)**: Logic synthesis, timing constraint validation ($F_{clk} = 166.67\text{ MHz}$, $T_{clk} = 6.000\text{ ns}$), area profiling, power analysis, and design rule check (DRC) sign-off.
* **Technology Library**: Generic Standard-Cell CMOS Library (`tech.lib`, Cadence C2S-EDA educational kit).

---

## 3. Policy & Manuscript Insertion Guidelines

### A. Double-Blind Review Mode (Initial Conference Submission)
In strict compliance with IEEE Double-Blind Review policies (e.g., IEEE VLSI TSA DAT Track):
* **Title & Header**: Author names, email addresses, department, and university name are **strictly omitted** (replaced with anonymous placeholders: `Anonymous Authors`, `Affiliation Omitted for Double-Blind Review`).
* **Acknowledgments Section**: Fully omitted or rendered as:
  > *"Acknowledgment: This section has been omitted to adhere to the IEEE double-blind review requirements."*
* **References**: Citations to any prior institutional work are written in third person.

### B. Camera-Ready Mode (Final Publication Upon Acceptance)
Upon acceptance, the author block and acknowledgments will be populated as follows:

```latex
\author{
    \IEEEauthorblockN{First Author\IEEEauthorrefmark{1} and Rakesh Palisetty\IEEEauthorrefmark{1}}
    \IEEEauthorblockA{\IEEEauthorrefmark{1}Department of Electrical Engineering, School of Engineering, Shiv Nadar University, Greater Noida, India\\
    Email: \{author\_email, rakesh.palisetty\}@snu.edu.in}
}
```

#### Official Acknowledgment Text:
> *"Acknowledgment: The authors would like to acknowledge the Chips to Startup (C2S) - EDA Programme, Ministry of Electronics and Information Technology (MeitY), Government of India, for providing access to the Cadence EDA tool suite at the Advanced VLSI Laboratory, Department of Electrical Engineering, Shiv Nadar University. The guidance and infrastructure support provided by the institution are gratefully acknowledged."*
