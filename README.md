# AXI4 Full-Duplex DMA UVM 1800.2 Verification IP (VIP), Coverage Closure & ASIC Synthesis

[![Methodology](https://img.shields.io/badge/UVM-IEEE%201800.2-blue.svg)](https://standards.ieee.org/standard/1800_2-2020.html)
[![Simulator](https://img.shields.io/badge/Cadence-Xcelium%20%7C%20IMC-orange.svg)]()
[![Synthesis](https://img.shields.io/badge/Cadence-Genus%2020.11-informational.svg)]()
[![Coverage](https://img.shields.io/badge/Functional%20Coverage-100.0%25%20(172%2F172)-brightgreen.svg)]()

## Overview

This repository implements an **IEEE 1800.2 Universal Verification Methodology (UVM)** verification environment, three reusable Verification IP (VIP) packages, an autonomous 5-stage algorithmic scoreboard, a 21-scenario verification plan (vPlan), metric-driven coverage closure, and **Cadence Genus ASIC logic synthesis** for the full-duplex AXI4 DMA subsystem (`axi_dma` and `axi_ram` in companion repository `axi4_rtl`).

Using this platform, an independent microarchitectural audit achieved **100.0% functional coverage (172/172 bins)**, **100.0% FSM coverage (21/21)**, and **97.13% post-waiver block coverage**, while exposing and rectifying a baseline RTL defect (**Defect D1**: premature status retirement prior to egress stream drain under downstream backpressure). Post-fix ASIC synthesis in Cadence Genus (`tech.lib`) closed timing at **166.67 MHz** with **+836.1 ps** setup slack (`Fmax = 193.65 MHz`), **54.61 kGE** area, and **150.86 mW** dynamic power.

### Credits
- **Author:** Akshansh Chaurasia
- **Supervisor:** Dr. Rakesh Palisetty
- **Affiliation:** Department of Electrical Engineering, Shiv Nadar University, Greater Noida, India

---

## Repository Structure

```text
axi4_vip/
├── uvm/
│   ├── tb_top.sv                          # Top-level testbench & dual-topology DUT/VIP binding
│   ├── tb_params_pkg.sv                   # Global bus width & configuration parameters
│   ├── interfaces/                        # SystemVerilog interfaces (axi_if, axis_if, dma_desc_if)
│   ├── vip/
│   │   ├── axi_mm_vip/                    # AXI4 Memory-Mapped VIP (axi_mm_pkg)
│   │   ├── axis_vip/                      # AXI4-Stream VIP (axis_pkg)
│   │   └── dma_desc_vip/                  # DMA Descriptor & Status VIP (dma_desc_pkg)
│   ├── env/
│   │   ├── dma_subsystem_env.sv           # 6-agent dual-mode UVM environment
│   │   ├── dma_scoreboard.sv              # 5-stage algorithmic scoreboard (14 invariants)
│   │   ├── dma_coverage.sv                # 12-covergroup, 172-bin functional coverage model
│   │   ├── axi_ram_env.sv                 # Standalone SRAM verification environment
│   │   ├── axi_scoreboard.sv              # Standalone SRAM scoreboard
│   │   └── axi_coverage.sv                # Standalone SRAM coverage model
│   ├── sequences/                         # 21 DMA feature/concurrency + SRAM sequences
│   ├── virtual_sequences/                 # Coordinated multi-agent virtual sequences
│   └── tests/                             # UVM test classes (21 DMA + 2 SRAM tests)
├── run_dir/
│   ├── Makefile                           # Cadence Xcelium / IMC regression & coverage flow
│   ├── filelist.f                         # RTL + UVM compilation filelist
│   ├── testlist.f                         # Active regression test registry
│   ├── waves.tcl                          # SimVision waveform probe script
│   └── pasted_imc_coverage_report.txt     # Final Cadence IMC hierarchical coverage report
├── asic/
│   ├── synth.tcl                          # Cadence Genus 20.11 synthesis & clock-gating script
│   ├── run_synth.sh                       # Synthesis runner (166.67 MHz / 6.000 ns target)
│   ├── axi_dma_synthesis_report.md        # Detailed synthesis analysis report
│   └── reports/                           # Genus area, timing, power, gates, QoR, check_design
├── docs/                                  # vPlan (XLSX), waiver sign-off, VIP & RTL specs
└── paper/                                 # IEEE manuscript (ieee_manuscript.tex), figures, scripts
```

---

## Verification Architecture

### 1. Three Reusable VIP Packages (`uvm/vip/`)
- **`axi_mm_pkg` (AXI4 Memory-Mapped VIP):** Reactive slave memory model and passive monitors enforcing 4KB boundary compliance (ARM AXI4 Rule A3.4.1), handshake stability, and configurable wait states.
- **`axis_pkg` (AXI4-Stream VIP):** Variable-length producer/consumer agents (1–256 beats) with contiguous `TKEEP` masking, idle bubbles, and reactive sink backpressure/freeze stalls.
- **`dma_desc_pkg` (DMA Descriptor VIP):** Drives read/write descriptors with tri-modal length distributions across all byte alignments and monitors status tag/byte-count completion.

### 2. Dual-Mode 6-Agent Environment & 5-Stage Scoreboard (`uvm/env/`)
- **`dma_subsystem_env`:** Supports standalone mode (active `axi_mm_vip` memory model for fault/delay injection) and loopback subsystem mode (connected to `axi_ram.v` with passive `axi_mm` monitors).
- **`dma_scoreboard.sv`:** Enforces **14 protocol, byte-enable (`WSTRB`/`TKEEP`), and zero-leak invariants** across five stages:
  1. MM2S Data Predictor (golden memory read + unaligned barrel-shift prediction)
  2. MM2S Stream Comparator (byte-for-byte payload, `TKEEP`, `TLAST`)
  3. S2MM Stream Ingestion (descriptor pairing, early termination, excess beat tracking)
  4. S2MM Memory Burst Comparator (`WSTRB`-masked write verification + 4KB checks)
  5. Status & Zero-Leak Sign-Off (`mm2s_queue`, `s2mm_queue`, `exp_axis_queue`, `exp_axi_wr_queue`, and orphan byte counters all verified `== 0` at `check_phase`).

---

## 21-Scenario Verification Plan (`run_dir/testlist.f`)

| Suite | Count | Covered Scenarios |
|---|---|---|
| **MM2S Read** | 6 | `dma_rd_nominal_test`, `dma_rd_multiburst_test`, `dma_rd_4kb_split_test`, `dma_rd_unaligned_test`, `dma_rd_partial_len_test`, `dma_rd_backpressure_test` |
| **S2MM Write** | 11 | `dma_wr_nominal_test`, `dma_wr_b2b_test`, `dma_wr_multiburst_test`, `dma_wr_4kb_split_test`, `dma_wr_unaligned_test`, `dma_wr_partial_len_test`, `dma_wr_early_term_test`, `dma_wr_excess_data_test`, `dma_wr_skew_test`, `dma_wr_stream_bubble_test`, `dma_wr_backpressure_test` |
| **Concurrency** | 4 | `dma_conc_nominal_test` (full-duplex), `dma_conc_identical_tag_test` (namespace isolation), `dma_conc_adjacent_addr_test` (4KB decode isolation), `dma_conc_backpressure_test` (opposing stall deadlock immunity) |
| **SRAM Standalone** | 2 | `sram_base_test`, `axi_sanity_test` |

---

## Coverage Closure & Defect D1 Summary

### Cadence IMC Hierarchical Coverage Closure (`axi_dma`)

| Metric | Raw Hit / Total | Waived | Post-Waiver |
|---|---|---|---|
| **Block** | 203 / 227 (89.43%) | 18 | **203 / 209 (97.13%)** |
| **Expression** | 86 / 96 (89.58%) | 5 | **86 / 91 (94.51%)** |
| **Toggle** | 1490 / 2333 (63.87%) | 721 | **1490 / 1612 (92.43%)** |
| **FSM (State+Arc)** | 21 / 21 (100.0%) | 0 | **21 / 21 (100.0%)** |
| **Code / Overall Avg** | 80.96% / 90.48% | -- | **94.69% / 97.35%** |
| **Functional (12 CGs)** | 172 / 172 (100.0%) | 0 | **172 / 172 (100.0%)** |

*(6 `SLVERR`/`DECERR` slave-error handler blocks are intentionally left unwaived as future fault-injection work; see `docs/code_coverage_signoff_waivers.md`.)*

### Baseline Defect Resolved (Defect D1)
Under egress backpressure (`tready = 0`), the baseline `axi_dma_rd.v` asserted `s_valid` completion immediately after `m_axi_rlast` while beats remained trapped in the internal stream pipeline. Fixing `axi_dma_rd.v` to gate completion until internal buffers drain and the final `TLAST`/`TREADY` beat handshakes eliminated the data-corruption hazard.

---

## ASIC Synthesis Results (`asic/reports/`)

Synthesized in **Cadence Genus 20.11** targeting `tech.lib` (`1.1 V`, `25 °C`, `Tclk = 6.000 ns`, automatic clock-gating):

| Metric | Value | Note |
|---|---|---|
| **Target Clock Frequency** | **166.67 MHz** | `Tclk = 6.000 ns` |
| **Worst / Total Negative Slack** | **+0.836 ns / 0.000 ns** | `+836.1 ps` (13.9% timing margin) |
| **Maximum Frequency ($F_{\max}$)** | **193.65 MHz** | `Tmin = 5.164 ns` |
| **Cell Count / Silicon Area** | **30,749 / 54,612 $\mu\text{m}^2$** | **54.61 kGE** |
| **Dynamic / Leakage / Total Power** | **150.86 / 0.84 / 151.70 mW** | Peak concurrent full-duplex |
| **DRVs / Unmapped Latches** | **0 / 0** | Clean synchronous netlist |

---

## Quick Start (Cadence Xcelium & Genus)

### Run UVM Simulations & Coverage (`run_dir/`)
```bash
cd run_dir

# Check elaboration across all topologies
make test_dma
make test_ram
make test_sys

# Run a single test (with optional SimVision GUI)
make run_dma TEST=dma_conc_backpressure_test
make gui_dma TEST=dma_rd_backpressure_test

# Run full 21-test DMA regression, merge coverage, and inspect in IMC
make regr_all_dma
make report_cov
make imc_gui
```

### Run ASIC Logic Synthesis (`asic/`)
```bash
cd asic
./run_synth.sh
```
Reports are generated in `asic/reports/` (`timing.rpt`, `area.rpt`, `power.rpt`, `gates.rpt`, `qor.rpt`, `check_design.rpt`).

---

## License

Released under the **MIT License**.
