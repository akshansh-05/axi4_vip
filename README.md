# AXI4 Full-Duplex DMA UVM 1800.2 Verification IP (VIP), Coverage Closure & ASIC Synthesis

[![Methodology](https://img.shields.io/badge/UVM-IEEE%201800.2-blue.svg)](https://standards.ieee.org/standard/1800_2-2020.html)
[![Simulator](https://img.shields.io/badge/Cadence-Xcelium%20%7C%20IMC-orange.svg)]()
[![Synthesis](https://img.shields.io/badge/Cadence-Genus%2020.11-informational.svg)]()
[![Coverage](https://img.shields.io/badge/Functional%20Coverage-100.0%25%20(172%2F172)-brightgreen.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Overview

This repository implements an **IEEE 1800.2 Universal Verification Methodology (UVM)** verification platform, three reusable Verification IP (VIP) packages, an autonomous 5-stage algorithmic scoreboard, a 21-scenario verification plan (vPlan), metric-driven coverage closure, and **Cadence Genus ASIC logic synthesis** for the full-duplex AXI4 DMA subsystem (`axi_dma` and `axi_ram` in companion repository [`axi4_rtl`](https://github.com/akshansh-05/axi4_rtl)).

Using this environment, an independent microarchitectural audit achieved **100.0% functional coverage (172/172 bins)**, **100.0% FSM coverage (21/21)**, and **97.13% post-waiver block coverage**, while exposing and rectifying a baseline RTL defect (**Defect D1**: premature status retirement prior to egress stream drain under downstream backpressure). Post-fix ASIC synthesis in Cadence Genus (`tech.lib`) closed timing at **166.67 MHz** with **+836.1 ps** setup slack (`Fmax = 193.65 MHz`), **54.61 kGE** area, and **150.86 mW** dynamic power.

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

## DUT Architecture Audited

![Top-Level Full-Duplex AXI4 DMA Subsystem Microarchitecture](paper/figures/fig1_dma_microarchitecture.png)

The audited `axi_dma` core (`ENABLE_UNALIGNED = 1`) bridges a 32-bit AXI4 Memory-Mapped master interface with independent 32-bit egress (`m_axis`) and ingress (`s_axis`) AXI4-Stream channels. Key hardware blocks include decoupled MM2S (`axi_dma_rd`) and S2MM (`axi_dma_wr`) datapaths, dual read FSMs, a 5-state write FSM with a 2-cycle skid FIFO, dynamic unaligned barrel shifters (`TKEEP`/`WSTRB`), and combinational ARM AXI4 Rule A3.4.1 4KB page-boundary clamping.

---

## Modular IEEE 1800.2 VIP Suite (`uvm/vip/`)

![Modular IEEE 1800.2 Reusable VIP Architecture](paper/figures/fig2_vip_architecture.png)

1. **`axi_mm_pkg` (AXI4 Memory-Mapped VIP):**
   - `axi_mm_driver` operates in reactive slave mode using a sparse associative memory model with controllable `AR`/`R`/`AW`/`W`/`B` handshake delays and byte-masked writes.
   - `axi_mm_monitor` checks handshake stability, `RLAST`/`WLAST` framing, and 4KB boundary compliance before broadcasting transactions via TLM analysis ports.
2. **`axis_pkg` (AXI4-Stream VIP):**
   - Drives variable-length ingress packets (`1–256` beats) with legal contiguous `TKEEP` masks and randomized idle bubbles.
   - Egress sink supports full line-rate consumption or reactive backpressure/freeze stalls (essential for triggering Defect D1).
3. **`dma_desc_pkg` (DMA Descriptor VIP):**
   - Issues read and write descriptors with tri-modal length randomization (`50%` 1–64 B, `35%` 65–512 B, `15%` 513–4096 B) across all four byte-offset alignments, and captures completion status reports.

---

## Integrated 6-Agent Environment & 5-Stage Scoreboard (`uvm/env/`)

![Integrated Six-Agent UVM Subsystem Verification Topology](paper/figures/fig3_uvm_env_topology.png)

### Dual-Topology Environment (`dma_subsystem_env`)
- **Standalone Mode (`DMA_STANDALONE`):** Binds the active `axi_mm_vip` slave memory model for deterministic fault injection, backpressure sweeping, and wait-state control.
- **Subsystem Loopback Mode:** Connects `axi_dma` directly to the RTL `axi_ram.v` slave while switching `axi_mm_vip` agents to passive protocol monitoring.

### Autonomous 5-Stage Algorithmic Scoreboard (`dma_scoreboard.sv`)

![Five-Stage Autonomous Algorithmic Scoreboard Architecture](paper/figures/fig4_scoreboard_architecture.png)

Enforces **14 real-time protocol, byte-enable, and zero-leak invariants** without static golden files:
1. **MM2S Data Predictor:** Captures read descriptors, slices golden memory bytes, applies expected unaligned barrel shifts, and populates `exp_axis_queue`.
2. **MM2S Stream Comparator:** Compares every egress beat byte-for-byte against `exp_axis_queue` while validating `TKEEP` and `TLAST`.
3. **S2MM Stream Ingestion:** Pairs incoming stream packets with active write descriptors, tracking early `TLAST` truncation or excess stream beats.
4. **S2MM Memory Burst Comparator:** Verifies every `m_axi` write beat against paired stream data under `WSTRB` masking, address progression, and `WLAST`.
5. **Status & Zero-Leak Sign-Off (`check_phase`):** Enforces tag matching, byte counts, and drain ordering, verifying all queues (`mm2s_queue`, `s2mm_queue`, `exp_axis_queue`, `exp_axi_wr_queue`) and orphan byte counters (`orphan_axis_bytes`, `orphan_axi_bytes`) equal `0` at simulation end.

---

## 21-Scenario Verification Plan (`run_dir/testlist.f`)

![Twenty-One-Scenario Verification Plan Test Suite Hierarchy](paper/figures/fig5_vplan_hierarchy.png)

| Suite | Test Name | Verification Objective |
|---|---|---|
| **MM2S Read (6)** | `dma_rd_nominal_test` | Baseline aligned 64 B memory-to-stream transfer |
| | `dma_rd_multiburst_test` | Multi-burst 256 B chunking & disjoint 4 B transfers |
| | `dma_rd_4kb_split_test` | ARM Rule A3.4.1 4KB page-boundary burst splitting |
| | `dma_rd_unaligned_test` | Unaligned source offsets (`addr[1:0]`) & barrel shifting (13–255 B) |
| | `dma_rd_partial_len_test` | Fractional 1–3 B tail `TKEEP` masking |
| | `dma_rd_backpressure_test` | Sustained egress `tready = 0` sink stalls (64–128 B) |
| **S2MM Write (11)** | `dma_wr_nominal_test` | Baseline aligned 64 B stream-to-memory transfer |
| | `dma_wr_b2b_test` | Back-to-back descriptor pipelining & 32-burst `B` credit saturation |
| | `dma_wr_multiburst_test` | Multi-burst 256 B & disjoint 4 B writes |
| | `dma_wr_4kb_split_test` | Single- and multi-burst 4KB boundary splitting |
| | `dma_wr_unaligned_test` | Unaligned destination head/tail `WSTRB` masking |
| | `dma_wr_partial_len_test` | Fractional 1–15 B transfers |
| | `dma_wr_early_term_test` | Premature `TLAST` truncation (including under backpressure) |
| | `dma_wr_excess_data_test` | Excess stream beats drained cleanly without deadlock |
| | `dma_wr_skew_test` | ±50-cycle skew between descriptor arrival and stream data |
| | `dma_wr_stream_bubble_test` | Randomized idle `tvalid = 0` bubbles mid-packet |
| | `dma_wr_backpressure_test` | Heavy `m_axi_wready` stalls (up to 30 cycles) exercising 2-cycle skid FIFO |
| **Concurrency (4)** | `dma_conc_nominal_test` | `CONC_01`: Wire-speed full-duplex concurrent MM2S + S2MM |
| | `dma_conc_identical_tag_test` | `CONC_02`: Identical command tags proving namespace isolation |
| | `dma_conc_adjacent_addr_test` | `CONC_03`: Adjacent non-overlapping buffers in the same 4KB page |
| | `dma_conc_backpressure_test` | `CONC_04`: Opposing cross-channel stalls proving deadlock immunity |
| **SRAM (2)** | `sram_base_test`, `axi_sanity_test` | Standalone `axi_ram.v` slave verification |

---

## Coverage Closure & Defect D1 Post-Mortem

### 4-Tier Functional Coverage Model (`uvm/env/dma_coverage.sv`)
Tracks **172 bins across 12 covergroups**: descriptor configurations & completion outcomes (`61` bins), stream packet lengths/masks/stalls (`23` bins), AXI4 burst lengths/strobes/wait states (`80` bins), and full-duplex concurrency invariants (`8` bins).

### Cadence IMC Hierarchical Coverage Closure (`axi_dma`)

| Metric | Raw Hit / Total | Waived | Post-Waiver | Scope / Notes |
|---|---|---|---|---|
| **Block** | 203 / 227 (89.43%) | 18 | **203 / 209 (97.13%)** | 100% non-error blocks; 6 `SLVERR`/`DECERR` unwaived |
| **Expression** | 86 / 96 (89.58%) | 5 | **86 / 91 (94.51%)** | 4 error + 1 vector condition unwaived |
| **Toggle** | 1490 / 2333 (63.87%) | 721 | **1490 / 1612 (92.43%)** | Dead + 1 MB upper length MSBs waived |
| **FSM (State+Arc)** | 21 / 21 (100.0%) | 0 | **21 / 21 (100.0%)** | Read `8/8`, Write `13/13` |
| **Code / Overall Avg** | 80.96% / 90.48% | -- | **94.69% / 97.35%** | Combined structural + functional |
| **Functional (12 CGs)** | 172 / 172 (100.0%) | 0 | **172 / 172 (100.0%)** | Tiers 1–4 closed across 21 tests |

*(Detailed waiver justifications are documented in `docs/code_coverage_signoff_waivers.md`.)*

### Defect D1: Premature Status Retirement Resolved
Under egress backpressure (`tready = 0`), the baseline `axi_dma_rd.v` pulsed completion (`s_valid`) immediately after `m_axi_rlast` while 8 of 16 stream beats remained trapped in internal pipeline registers for 110 ns (18 clock cycles). Fixing `axi_dma_rd.v` to gate completion until internal buffers drain and the final `TLAST`/`TREADY` beat handshakes eliminated the hazard:

| Baseline Core (`t ≈ 1020 ns` premature `s_valid`) | Rectified Core (`t = 275 ns` synchronized drain) |
|---|---|
| ![Defect D1 Baseline Waveform](paper/figures/fig6a_status_bug_waveform.png) | ![Defect D1 Rectified Waveform](paper/figures/fig6b_status_fixed_waveform.png) |

---

## ASIC Synthesis Results (`asic/reports/`)

Synthesized in **Cadence Genus 20.11** targeting `tech.lib` (`1.1 V`, `25 °C`, `Tclk = 6.000 ns`, 20% I/O delays, automatic clock-gating):

| Parameter / Metric | Synthesis Value | Unit / Note |
|---|---|---|
| **Target Technology Library** | Generic (`tech.lib`) | Cadence Educational Kit |
| **Target Clock Frequency ($F_{\text{clk}}$)** | **166.67** | MHz (`Tclk = 6.000 ns`) |
| **Worst / Total Negative Slack** | **+0.836 / 0.000** | ns (`+836.1 ps`, 13.9% timing margin) |
| **Maximum Frequency ($F_{\max}$)** | **193.65** | MHz (`Tmin = 5.164 ns` critical path) |
| **Cell Count / Silicon Area** | **30,749 / 54,612** | Cells / $\mu\text{m}^2$ (**54.61 kGE**) |
| **Dynamic / Leakage / Total Power** | **150.86 / 0.84 / 151.70** | mW (Peak concurrent full-duplex) |
| **DRVs / Unmapped Latches** | **0 / 0** | Pure synchronous netlist |

---

## Quick Start (Cadence Xcelium & Genus)

### Run UVM Simulations & Coverage (`run_dir/`)
```bash
cd run_dir

# Elaboration checks across all topologies
make test_dma
make test_ram
make test_sys

# Run individual tests (CLI or SimVision GUI)
make run_dma TEST=dma_conc_backpressure_test
make gui_dma TEST=dma_rd_backpressure_test

# Suite-level regressions or full 21-test closure
make regr_mm2s
make regr_s2mm
make regr_conc
make regr_all_dma

# Merge and inspect Cadence IMC coverage
make merge_cov
make report_cov
make imc_gui
```

### Run ASIC Logic Synthesis (`asic/`)
```bash
cd asic
./run_synth.sh
```
Synthesis reports are written to `asic/reports/` (`timing.rpt`, `area.rpt`, `power.rpt`, `gates.rpt`, `qor.rpt`, `check_design.rpt`).

---

## License

Released under the **MIT License**.
