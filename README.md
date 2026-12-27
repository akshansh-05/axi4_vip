# AXI4 Full-Duplex DMA — IEEE 1800.2 UVM Verification, Coverage Closure & Pre-Layout Synthesis

[![Methodology](https://img.shields.io/badge/UVM-IEEE%201800.2-blue.svg)](https://standards.ieee.org/standard/1800_2-2020.html)
[![Simulator](https://img.shields.io/badge/Cadence-Xcelium%20%7C%20IMC-orange.svg)]()
[![Synthesis](https://img.shields.io/badge/Cadence-Genus%2020.11-informational.svg)]()
[![Coverage](https://img.shields.io/badge/Functional%20Coverage-100.0%25%20(172%2F172)-brightgreen.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Overview

This repository implements an **IEEE 1800.2 Universal Verification Methodology (UVM)** platform (`9,962` lines of SystemVerilog across `90` files) auditing an open-source full-duplex AXI4 DMA controller (`2,438` lines of Verilog across `4` files in companion repository [`axi4_rtl`](https://github.com/akshansh-05/axi4_rtl), based on [`verilog-axi`](https://github.com/alexforencich/verilog-axi)).

The environment integrates **three reusable Verification IP (VIP) packages** into a **six-agent dual-mode topology**, driven by a **five-stage autonomous scoreboard** (zero static golden files) and a **12-covergroup, 172-bin functional coverage model** across **21 feature tests** (`55` sub-scenarios). During backpressure stress, the scoreboard exposed a baseline RTL defect (**Defect D1**: premature MM2S completion before buffered stream beats drained), which was rectified and closed at **100.0% functional**, **100.0% FSM**, and **97.13% post-waiver block coverage** in Cadence Xcelium/IMC, followed by pre-layout logic synthesis in Cadence Genus at **166.67 MHz** (`+836.1 ps` setup slack).

### Credits
- **Author:** Akshansh Chaurasia
- **Supervisor:** Dr. Rakesh Palisetty
- **Affiliation:** Department of Electrical Engineering, Shiv Nadar University, Greater Noida, India

---

## Repository Structure

```text
axi4_vip/
├── uvm/
│   ├── tb_top.sv                          # Top-level testbench & 3-topology DUT/VIP binding
│   ├── tb_params_pkg.sv                   # Global bus width & configuration parameters
│   ├── interfaces/                        # axi_if, axis_if, dma_desc_if (Preponed #1step / #0 CBs)
│   ├── vip/
│   │   ├── axi_mm_vip/                    # AXI4 Memory-Mapped VIP (axi_mm_pkg)
│   │   ├── axis_vip/                      # AXI4-Stream VIP (axis_pkg)
│   │   └── dma_desc_vip/                  # DMA Descriptor & Status VIP (dma_desc_pkg)
│   ├── env/
│   │   ├── dma_subsystem_env.sv           # 6-agent dual-mode UVM environment
│   │   ├── dma_scoreboard.sv              # 5-stage algorithmic scoreboard (14 invariants)
│   │   └── dma_coverage.sv                # 4-tier, 12-covergroup, 172-bin coverage model
│   ├── sequences/                         # 21 DMA feature/concurrency + SRAM sequences
│   ├── virtual_sequences/                 # Coordinated multi-agent virtual sequences
│   └── tests/                             # UVM test classes (21 DMA + 2 SRAM tests)
├── DMA_vPLAN/                             # AXI4_DMA_vPlan.xlsx (21 scenarios, 55 sub-scenarios)
├── run_dir/
│   ├── Makefile                           # Cadence Xcelium / IMC regression & coverage flow
│   ├── filelist.f                         # RTL + UVM compilation filelist
│   ├── testlist.f                         # Active regression test registry
│   ├── waves.tcl                          # SimVision waveform probe script
│   └── pasted_imc_coverage_report.txt     # Final Cadence IMC hierarchical coverage report
├── asic/
│   ├── scripts/synth.tcl                  # Cadence Genus 20.11 synthesis script (tutorial.lib)
│   ├── run_synth.sh                       # Synthesis runner (166.67 MHz / 6.000 ns target)
│   ├── axi_dma_synthesis_report.md        # Detailed pre-layout synthesis report
│   └── reports/                           # timing, area, power, gates, qor, check_design, schematic
├── docs/                                  # vPlan, waiver sign-off, VIP & RTL specs
└── paper/                                 # IEEE manuscript (ieee_manuscript_4page.tex) & figures
```

---

## 1. Audited DUT Overview (`axi_dma`)

![Top-Level Full-Duplex AXI4 DMA Subsystem Microarchitecture](paper/figures/fig1_dma_microarchitecture.png)

The audited `axi_dma` core (`ENABLE_UNALIGNED = 1`) bridges a 32-bit AXI4 Memory-Mapped master interface with independent 32-bit egress (`m_axis_read_data_*`) and ingress (`s_axis_write_data_*`) AXI4-Stream channels:
- **MM2S Read Engine (`axi_dma_rd`):** Dual FSMs decouple `AR` burst generation from `R`-to-Stream packing through a combinational barrel shifter (`addr[1:0]`), a half-full throttled output FIFO, tail `TKEEP` masking, and `TLAST` framing.
- **S2MM Write Engine (`axi_dma_wr`):** A 5-state FSM (`IDLE`, `START`, `WRITE`, `FINISH_BURST`, `DROP_DATA`) paired with a 2-stage skid pipeline and output FIFO absorbs `AW`/`W` stalls, masks unaligned head/tail `WSTRB` lanes, zero-pads early `TLAST` truncations, drains excess beats without deadlock, and tracks up to 32 in-flight write bursts via a status FIFO.
- **4KB Page-Boundary Clamping (ARM Rule A3.4.1):** Both engines enforce $n = \min(\text{rem\_len},\ 4096 - \text{addr}[11{:}0],\ 64 - \text{addr}[1{:}0])$ and $\text{AxLEN} = \lceil(\text{addr}[1{:}0] + n)/4\rceil - 1$.
- **RTL Changes from Base Core:** Pruned six unused AXI4 sideband outputs (`AWLOCK/CACHE/PROT`, `ARLOCK/CACHE/PROT`) in `axi_dma.v` and rectified the MM2S completion-drain bug in `axi_dma_rd.v`.

---

## 2. Modular IEEE 1800.2 VIP Suite (`uvm/vip/`)

![Modular IEEE 1800.2 Reusable VIP Architecture](paper/figures/fig2_vip_architecture.png)

All three VIPs synchronize drivers and monitors using SystemVerilog clocking blocks (`default input #1step output #0`), sampling in the Preponed region and driving in the Reactive Non-Blocking region to eliminate delta-cycle races. Sequence items enforce protocol rules as **hard constraints** while keeping scenario parameters **`soft`** for clean inline `randomize() with {}` overrides:

1. **`axi_mm_pkg` (AXI4 Memory-Mapped VIP):**
   - `axi_rd_driver` and `axi_wr_driver` operate in reactive slave mode with deterministic sparse read data (`0xA000_0000 | addr`), configurable `ARREADY`/`AWREADY`/`WREADY` stalls, and `R` inter-beat bubbles.
   - `axi_rd_monitor` / `axi_wr_monitor` broadcast burst transactions over analysis ports; `axi_seq_item` enforces `c_4kb_boundary`, `c_wrap_rules`, `c_size_limit`, and dynamic `c_array_sizes`.
2. **`axis_pkg` (AXI4-Stream VIP):**
   - Produces 1–256 beat packets (`axis_seq_item`) with legal continuous `TKEEP` framing (`c_keep_default`) and randomized `TVALID` idle bubbles.
   - Egress consumer (`axis_rd_driver`) supports line-rate reception or multi-cycle `TREADY` freeze stalls.
3. **`dma_desc_pkg` (DMA Descriptor VIP):**
   - Issues tagged read/write descriptors (`dma_desc_seq_item`) using a `soft` tri-modal length `dist` (`[1:64] :/ 50`, `[65:512] :/ 35`, `[513:4096] :/ 15`) and monitors completion status (`status_tag`, `status_len`, `status_error`).

---

## 3. Six-Agent Dual-Topology Environment (`dma_subsystem_env`)

![Integrated Six-Agent UVM Subsystem Verification Topology](paper/figures/fig3_uvm_env_topology.png)

`dma_subsystem_env` integrates 6 agents across 2 switchable topologies via `uvm_config_db` (`UVM_ACTIVE` vs. `UVM_PASSIVE` without changing hierarchy):
- **DMA Standalone Mode (`DMA_STANDALONE`):** `axi_rd_agent` and `axi_wr_agent` act as active VIP slave responders for deterministic backpressure and bubble injection.
- **Subsystem Loopback Mode (`SUBSYSTEM`):** Connects `axi_dma` to the RTL `axi_ram` slave while switching both `axi_mm_vip` agents to passive monitoring.
- **Descriptor & Stream Agents:** `dma_rd_desc_agent`, `dma_wr_desc_agent`, `axis_wr_agent` (ingress producer), and `axis_rd_agent` (egress consumer) run as active drivers/monitors, coordinated by virtual sequences.

---

## 4. Five-Stage Autonomous Scoreboard (`dma_scoreboard`)

![Five-Stage Autonomous Algorithmic Scoreboard Architecture](paper/figures/fig4_scoreboard_architecture.png)

Using `uvm_analysis_imp_decl` across 8 passive monitor ports (4 MM2S, 4 S2MM), `dma_scoreboard` verifies 14 protocol, byte-alignment, and zero-leak invariants dynamically without static golden files:

1. **Stage 1 — MM2S Predictor:** Tracks read descriptors, verifies `AR` burst address progression, and uses byte-windowing (`[start_addr, start_addr + xfer_len - 1]`) to extract expected bytes while discarding unaligned leading and inactive tail lanes.
2. **Stage 2 — MM2S Stream Comparator:** Filters egress `AXIS` beats by `TKEEP`, verifies 1-to-1 `TLAST` framing and length, and compares byte-for-byte against predicted data.
3. **Stage 3 — S2MM Stream Ingestion & Skew Buffer:** Pairs ingress stream packets with write descriptors; buffers early-arriving packets in `unmatched_axis_pkts` when stream data precedes the descriptor (`±50`-cycle skew).
4. **Stage 4 — S2MM Memory Comparator:** Validates `AW` burst addresses, `4KB` compliance, `<= 16`-beat burst limits, `BRESP == OKAY`, and compares `WDATA` under `WSTRB` filtering (ignoring zero-strobe padding beats on early `TLAST` truncation).
5. **Stage 5 — Completion Status, Temporal Order & Zero-Leak `check_phase`:** Verifies tag FIFO ordering (`SCB_MM2S_OOO`), actual written byte counts, excess-beat drop safety (`SCB_S2MM_DROP_CHECK`), **stream-drain completion timing (`SCB_MM2S_EARLY_STATUS`)**, and asserts at end-of-test that all descriptor queues, skew buffers, and residual byte queues are empty.

---

## 5. Twenty-One-Scenario Verification Plan (`DMA_vPLAN/`)

![Twenty-One-Scenario Verification Plan Test Suite Hierarchy](paper/figures/fig5_vplan_hierarchy.png)

The verification plan spans **21 feature tests** (**55 sub-scenarios** in `DMA_vPLAN/AXI4_DMA_vPlan.xlsx`) plus 2 standalone SRAM sanity tests (`axi_sanity_test`, `sram_base_test`):

| Suite | Test Name | Verification Objective |
|---|---|---|
| **MM2S Read (6)** | `dma_rd_nominal_test` | Baseline aligned 64 B memory-to-stream transfer |
| | `dma_rd_multiburst_test` | Multi-burst 256 B chunking & disjoint 4 B transfers |
| | `dma_rd_4kb_split_test` | ARM Rule A3.4.1 4KB page-boundary burst splitting |
| | `dma_rd_unaligned_test` | Unaligned source offsets (`+1/+2/+3 B`) & barrel shifting (13–255 B) |
| | `dma_rd_partial_len_test` | Fractional `13/14/15 B` tail `TKEEP` masking (`4'b0001`, `4'b0011`, `4'b0111`) |
| | `dma_rd_backpressure_test` | Sustained egress `TREADY = 0` stalls + `AR`/`R` bubbles (64–128 B) |
| **S2MM Write (11)** | `dma_wr_nominal_test` | Baseline aligned 64 B stream-to-memory transfer |
| | `dma_wr_b2b_test` | Back-to-back descriptor pipelining & 32-entry `status_fifo` wrap |
| | `dma_wr_multiburst_test` | Multi-burst 256 B & disjoint 4 B writes |
| | `dma_wr_4kb_split_test` | Single- and multi-burst 4KB boundary splitting |
| | `dma_wr_unaligned_test` | Unaligned destination head/tail `WSTRB` masking |
| | `dma_wr_partial_len_test` | Fractional `1–15 B` transfers |
| | `dma_wr_early_term_test` | Premature `TLAST` truncation (including under `WREADY` stalls) |
| | `dma_wr_excess_data_test` | Excess stream beats drained cleanly without bus deadlock |
| | `dma_wr_skew_test` | `±50`-cycle skew between descriptor arrival and stream data |
| | `dma_wr_stream_bubble_test` | Randomized `TVALID = 0` idle bubbles mid-packet |
| | `dma_wr_backpressure_test` | Heavy `WREADY = 0` stalls (up to 30 cycles) stressing 2-stage skid buffer |
| **Concurrency (4)** | `dma_conc_nominal_test` | Wire-speed simultaneous MM2S + S2MM full-duplex transfer |
| | `dma_conc_identical_tag_test` | Identical command tags across both engines (namespace isolation) |
| | `dma_conc_adjacent_addr_test` | Adjacent non-overlapping buffers in the same 4KB page |
| | `dma_conc_backpressure_test` | Opposing cross-channel stalls proving deadlock immunity |

---

## 6. Coverage Closure & Defect D1 Resolution

### 4-Tier Functional & Structural Coverage (`dma_coverage.sv` + Cadence IMC)
The functional model tracks **172 bins across 12 covergroups** (`61` descriptor, `23` stream, `80` AXI4, and `8` concurrency bins, plus illegal protocol traps):

| Metric | Raw Hit / Total | Waived | Post-Waiver | Scope / Notes |
|---|---|---|---|---|
| **Block** | 203 / 227 (89.43%) | 18 | **203 / 209 (97.13%)** | 100% non-error blocks; 6 `SLVERR`/`DECERR` handlers unwaived |
| **Expression** | 86 / 96 (89.58%) | 5 | **86 / 91 (94.51%)** | 4 error + 1 vector condition unwaived |
| **Toggle** | 1490 / 2333 (63.87%) | 721 | **1490 / 1612 (92.43%)** | Dead sidebands + 1 MB upper length MSBs waived |
| **FSM (State+Arc)** | 21 / 21 (100.0%) | 0 | **21 / 21 (100.0%)** | Read `8/8`, Write `13/13` |
| **Code / Overall Avg\*** | 80.96% / 90.48% | -- | **94.69% / 97.35%** | Combined structural + functional |
| **Functional (12 CGs)** | 172 / 172 (100.0%) | 0 | **172 / 172 (100.0%)** | Tiers 1–4 closed across all 21 tests |

*\*`Code Avg` covers block, expression, and toggle coverage. Detailed waiver justifications are in [`docs/code_coverage_signoff_waivers.md`](docs/code_coverage_signoff_waivers.md).*

### Defect D1: Premature Status Retirement Resolved
Under egress backpressure (`_tready = 0`), the baseline `axi_dma_rd.v` pulsed completion (`s_valid = 1`) immediately after `m_axi_rlast` at `t = 1035 ns`, while `9 of 16` beats remained stalled/buffered—`110 ns` (`11` cycles at `100 MHz`) before `_tlast` asserted at `t = 1145 ns` and `120 ns` (`12` cycles) before final retirement at `t = 1155 ns`. Software observing premature `s_valid` could treat the transfer as delivered while beats remained buffered inside the controller.

| Baseline Core (`t = 1035 ns` premature `s_valid`) | Rectified Core (`t = 275 ns` synchronized drain) |
|---|---|
| ![Defect D1 Baseline Waveform](paper/figures/fig6a_status_bug_waveform.png) | ![Defect D1 Rectified Waveform](paper/figures/fig6b_status_fixed_waveform.png) |

Gating `axi_dma_rd.v` status retirement until the burst finishes, output buffers drain, and the final `TLAST && TREADY` handshake completes eliminated the hazard.

---

## 7. Pre-Layout Logic Synthesis (`asic/reports/`)

Synthesized in **Cadence Genus 20.11** targeting `tutorial.lib` (Cadence generic CMOS tutorial library, unspecified technology node, `AL_LARGE` enclosed wireload, `Tclk = 6.000 ns`, `100 ps` uncertainty, `1.200 ns` I/O delays, vectorless power without a VCD/SAIF activity file):

| Parameter / Metric | Synthesis Value | Unit / Note |
|---|---|---|
| **Target Technology Library** | Generic CMOS (`tutorial.lib`) | Unspecified node, `AL_LARGE` wireload |
| **Target Clock Frequency ($F_{\text{clk}}$)** | **166.67** | MHz (`Tclk = 6.000 ns`) |
| **Worst / Total Negative Slack** | **+0.836 / 0.000** | ns (`+836.1 ps`, 13.9% timing margin) |
| **Maximum Frequency ($F_{\max}$)** | **193.65** | MHz (`Tmin = 5.164 ns`; `4.964 ns` 32-stage critical path) |
| **Cell Count (Seq / Comb)** | **30,749** | `4,652` Seq (`15.1%`) / `26,097` Comb |
| **Estimated Cell Area** | **54,612.0** | $\mu\text{m}^2$ (`63.45%` S2MM, `36.55%` MM2S; `51.1%` Seq Area) |
| **Estimated Dynamic Switching Power** | **150.86** | mW (Vectorless: `113.41` Logic + `37.45` Reg) |
| **DRVs / Unmapped Latches** | **0 / 0** | Pure synchronous netlist |

![Cadence Genus Synthesized Gate-Level Schematic (axi_dma)](asic/reports/genus_synthesized_schematic.png)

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

### Run Pre-Layout Logic Synthesis (`asic/`)
```bash
cd asic
./run_synth.sh
```
Synthesis reports are written to `asic/reports/` (`timing.rpt`, `area.rpt`, `power.rpt`, `gates.rpt`, `qor.rpt`, `check_design.rpt`).

---

## License

Released under the **MIT License**.
