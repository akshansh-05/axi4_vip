# A Layered UVM Multi-VIP and Algorithmic Scoreboard Architecture for a Full-Duplex AXI4 DMA Controller

**Target Conference:** IEEE International VLSI Symposium on Technology, Systems and Applications (VLSI TSA 2027)  
**Track:** Design Automation and Test Methodology (DAT Track)  
**Specific Topic:** *Design Verification, Modeling, and Simulation*  
**Review Policy:** Double-Blind Review Mode (Author identification strictly omitted)  
**Target Manuscript Length:** Strictly 6 Pages Maximum (IEEE Standard Two-Column Format)

---

## Abstract

Direct Memory Access (DMA) engines constitute critical bandwidth and protocol-compliance bottlenecks in heterogeneous System-on-Chip (SoC) architectures interfacing high-throughput network interfaces, edge AI accelerators, and streaming signal processors. Conventional semi-duplex or shared-arbiter DMA controllers incur bus turnaround penalties, datapath stalls, and structural hazards under simultaneous ingress and egress streaming traffic. This paper presents a layered Universal Verification Methodology (UVM 1800.2) multi-VIP and algorithmic scoreboard architecture used to perform an independent verification audit and IP-hardening closure on a full-duplex AXI4 DMA subsystem, followed by ASIC logic synthesis. The hardware microarchitecture features decoupled Memory-to-Stream (MM2S) and Stream-to-Memory (S2MM) execution datapaths, dual concurrent read finite state machines (FSMs), a 5-state write FSM backed by a 2-cycle skid FIFO, dynamic barrel shifters for arbitrary byte-lane alignment, and combinational 4KB page boundary clamp logic conforming to ARM AXI4 Rule A3.4.1. To achieve rigorous protocol and corner-case closure, three reusable Verification IP (VIP) packages (`axi_mm_pkg`, `axis_pkg`, and `dma_desc_pkg`) are architected from first principles and integrated into a 6-agent layered verification environment (`dma_subsystem_env`) driven by an autonomous 5-stage algorithmic scoreboard enforcing 14 protocol, byte-enable, and zero-leak invariants. Guided by a 21-scenario Verification Plan (vPlan), the regression suite exercises multi-burst fragmentation, 4KB boundary splitting, arbitrary unaligned barrel shifting, fractional tail truncation, early `TLAST` termination, excess stream draining, asynchronous descriptor-to-stream skew, 32-burst credit backpressure, and heavy cross-channel stalls—augmented by a 4-class orthogonal concurrency suite that avoids Cartesian state-space explosion. A 12-covergroup, 172-bin hierarchical coverage model (`dma_coverage.sv`) achieves **100.0% functional coverage (172/172 bins)**, **100.0% FSM coverage (21/21)**, and **97.13% post-waiver block coverage (94.51% expression, 92.43% toggle)** in Cadence Xcelium and IMC while exposing a critical baseline RTL defect: premature output status retirement prior to egress stream drain. Logic synthesis in Cadence Genus using a generic standard-cell CMOS library (`tech.lib`) achieves timing closure at 166.67 MHz ($T_{clk} = 6.000\text{ ns}$) with +836.1 ps positive setup slack ($F_{\max} = 193.65\text{ MHz}$), occupying $54{,}612\ \mu\text{m}^2$ (54.61 kGE) and dissipating 150.86 mW dynamic power under peak concurrent switching.

**Keywords:** AXI4 Protocol, Direct Memory Access (DMA), Full-Duplex Architecture, UVM 1800.2, Verification IP (VIP), Algorithmic Scoreboard, Functional Coverage Closure, Logic Synthesis, Cadence Xcelium, Cadence Genus.

---

## Section I: Introduction and Motivation

Modern heterogeneous SoCs—spanning edge AI inferencing engines, software-defined radios, 5G baseband pipelines, and high-speed NICs—demand sustained, zero-bubble data movement between address-less streaming peripherals and address-mapped system memory (DDR/SRAM) without host CPU intervention. Standard DMA implementations suffer from four architectural and verification challenges:

1. **Semi-Duplex Turnaround Penalties:** Monolithic DMAs sharing internal address calculators, arbiters, or buffer pools incur pipeline flushes and arbitration bubbles when interleaving MM2S and S2MM traffic, degrading effective memory bandwidth.
2. **Unaligned Byte-Lane & Strobing Hazards:** Arbitrary source/destination byte offsets require dynamic barrel shifting and prefix/suffix `WSTRB`/`TKEEP` masking so adjacent memory words are never corrupted.
3. **ARM AXI4 4KB Boundary Constraints:** Section A3.4.1 of the AMBA AXI4 specification prohibits bursts from crossing 4KB physical page boundaries, requiring real-time combinational clamping and burst fragmentation to prevent slave address-wrap or interconnect decode errors (`SLVERR`/`DECERR`).
4. **Concurrent Subsystem Verification Complexity:** Although AXI4 read (`AR`/`R`) and write (`AW`/`W`/`B`) channels are logically independent, they converge on shared memory crossbars. Asymmetric backpressure—memory write throttling concurrent with stream sink stalls—creates subtle pipeline drain hazards, descriptor-to-stream temporal skew, and deadlock risks that directed unit tests miss.

### Primary Contributions
* **Decoupled Full-Duplex Architecture:** Independent MM2S (`axi_dma_rd.v`) and S2MM (`axi_dma_wr.v`) datapaths with dual read FSMs, a 5-state write FSM, a 2-cycle skid FIFO, dynamic barrel shifters, and hardware 4KB boundary clamping.
* **Reusable Multi-VIP Infrastructure:** Three standalone IEEE 1800.2 VIPs (`axi_mm_pkg`, `axis_pkg`, `dma_desc_pkg`) supporting active/passive modes, reactive memory emulation, and constrained-random protocol shaping.
* **Layered Environment & 5-Stage Scoreboard:** A 6-agent topology (`dma_subsystem_env`) supporting standalone and RTL-memory loopback modes, paired with a 14-checker algorithmic scoreboard enforcing `WSTRB` reconstruction and phase-end zero-leak invariants.
* **21-Scenario vPlan & Orthogonal Concurrency:** Systematic feature closure across 6 MM2S, 11 S2MM, and 4 orthogonal concurrency tests, exposing and rectifying a silicon-critical premature status retirement hazard (Defect D1).
* **Metric-Driven Closure & Synthesis:** A 12-covergroup model in Cadence Xcelium/IMC and timing-closed synthesis in Cadence Genus (166.67 MHz, +836.1 ps slack, 54.61 kGE), partitioned across dual open-source repositories (`axi4_rtl` and `axi4_vip`).

---

## Section II: AXI4 DMA Subsystem Microarchitecture

To evaluate the verification architecture on realistic hardware, an open-source full-duplex AXI4 DMA controller (`axi_dma.v`) served as the baseline DUT for an independent verification audit. The controller bridges a 32-bit AXI4 Memory-Mapped master interface with independent 32-bit ingress and egress AXI4-Stream ports (Fig. 1).

![Fig. 1. Top-Level Full-Duplex AXI4 DMA Subsystem Microarchitecture](figures/fig1_dma_microarchitecture.png)
*Fig. 1. Top-Level Full-Duplex AXI4 DMA Subsystem Microarchitecture illustrating decoupled MM2S and S2MM datapaths, state machines, unaligned barrel shifters, 2-cycle write skid buffer, and shared AXI4 memory interface.*

### A. MM2S (Memory-to-Stream) Read Engine (`axi_dma_rd.v`)
The MM2S engine offloads memory blocks into a continuous AXI4-Stream (`m_axis_*`) using **two concurrent, loosely coupled FSMs** to decouple address issuance from data formatting:
* **Read Command FSM (`CMD_IDLE`, `CMD_ADDR`, `CMD_WAIT`):** Upon descriptor handshake (`desc_valid && desc_ready`), computes the clamped beat count:
  $$\text{burst\_len} = \min\left(16,\ \lceil \text{bytes\_remaining} / 4 \rceil,\ \text{clamp\_beats}\right)$$
  driving `ARADDR` and `ARLEN = burst_len - 1`, and looping until the descriptor byte count is exhausted.
* **Read Data FSM (`DATA_IDLE`, `DATA_BURST`):** Routes incoming `RDATA` beats through a combinational barrel shifter parameterized by `src_addr[1:0]`, discarding unaligned prefix bytes and packing continuous words onto `m_axis_tdata`. Full words assert `TKEEP = 4'b1111`, while the terminal beat asserts `m_axis_tlast` with fractional mask $\text{TKEEP}_{\text{final}} = (1 \ll \text{final\_bytes}) - 1$.

### B. S2MM (Stream-to-Memory) Write Engine (`axi_dma_wr.v`)
The S2MM engine ingests `s_axis_*` packets and commits them to AXI4 memory via a **5-state Write FSM** (`STATE_IDLE`, `STATE_ADDR`, `STATE_WRITE`, `STATE_RESP`, `STATE_DONE`):
* **2-Cycle Skid Buffer FIFO (`skid_reg0`, `skid_reg1`):** Because AXI4-Stream forbids retracting `TVALID` once asserted, downstream memory stalls (`WREADY = 0`) are absorbed into two skid registers before deasserting `s_axis_tready`, ensuring lossless backpressure propagation.
* **Dynamic `WSTRB` Synthesis:** Combinational lane-enable logic masks unaligned head bytes ($\text{WSTRB}_0 = 4'\text{b1111} \ll \text{dst\_addr}[1:0]$), drives `4'b1111` on intermediate beats, and applies tail masking $\text{WSTRB}_{\text{final}} = \text{WSTRB}_i \ \& \ ((1 \ll \text{tail\_bytes}) - 1)$ on the terminal beat.
* **Early `TLAST` & Excess Drain:** Premature `s_axis_tlast` triggers burst truncation (zero-strobe padding `WSTRB = 4'b0000` to satisfy fixed `AWLEN` commitments) and updates `status_len`, whereas excess stream beats beyond `buffer_len` are drained cleanly without bus hang.

### C. Hardware 4KB Page Boundary Clamp Arithmetic
Conforming to ARM AXI4 Section A3.4.1, combinational clamp logic in both engines prevents bursts from crossing 4KB (`12'hFFF`) boundaries:
$$\text{bytes\_to\_page\_boundary} = 13'\text{h1000} - \text{addr}[11:0]$$
$$\text{AxLEN} = \min\left(16,\ \lceil \text{remaining\_len} / 4 \rceil,\ \lceil \text{bytes\_to\_page\_boundary} / 4 \rceil\right) - 1$$
Transfers spanning a page edge are deterministically fragmented into a clamped leading burst ending at `0x000` and a subsequent burst starting at the new page boundary.

---

## Section III: Reusable Verification IP (VIP) Development

Three modular, IEEE 1800.2-compliant VIP packages were engineered from first principles (Fig. 2).

![Fig. 2. Reusable Verification IP (VIP) Architecture](figures/fig2_vip_architecture.png)
*Fig. 2. Modular IEEE 1800.2-Compliant Reusable Verification IP (VIP) Architecture showing internal agent structure, reactive driver mechanisms, monitors, and analysis exports across AXI-MM, AXI-Stream, and DMA Descriptor packages.*

### A. AXI4 Memory-Mapped VIP (`axi_mm_pkg`)
* **Protocol-Constrained Transactions (`axi_seq_item`):** Models 5-channel AXI4 bursts ($W_D = 32$, $W_A = 16$, $W_{ID} = 8$) with dynamically sized `data[]`, `strb[]`, and `data_delay[]` arrays of length $(\text{len} + 1)$ and $\text{size} = 2$ (4 B/beat). Constraints enforce ARM Rule A3.4.1 non-crossing ($(\text{addr} \bmod 4096) + ((\text{len}+1)\cdot 2^{\text{size}}) \le 4096$), legal `WRAP` lengths ($\text{len} \in \{1, 3, 7, 15\}$), and configurable wait-state injection (`addr_delay`, `data_delay[i] \in [0:3]`).
* **Reactive Memory Slave & Master Driver:** Configurable via `axi_agent_config`. In Reactive Slave mode, it queues `ARVALID`/`AWVALID` requests (`ar_fifo`, `aw_fifo`), services reads from a sparse associative memory array ($32'\text{hA000\_0000} \mid ((\text{addr} + 4i) \ \& \ 16'\text{hFFFF})$) with `ARREADY` throttling and exact `RLAST` framing, and commits `WSTRB`-masked writes before returning `BRESP = OKAY`.
* **Passive Monitors (`axi_rd_monitor`, `axi_wr_monitor`):** Reconstruct burst-level transactions from pin activity, asserting ARM Rule A3.2.1 payload stability (`VALID` until `READY`), `RLAST`/`WLAST` beat-index alignment, and 4KB compliance before broadcasting over `uvm_analysis_port`.

### B. AXI4-Stream VIP (`axis_pkg`)
* **Continuous-Stream Constraints (`axis_seq_item`):** Dynamic packet sizing $\text{data.size}() \in [1:256]$ beats. Enforces ARM AMBA 4 Section 2.4.1 continuous byte framing ($\text{keep}[i] = 4'\text{b1111}$ for intermediate beats; $\text{keep}[\text{last}] \in \{4'\text{b0001}, 4'\text{b0011}, 4'\text{b0111}, 4'\text{b1111}\}$ without internal holes) and randomized inter-beat bubbles (`soft delay[i] inside {[0:5]}`).
* **Producer/Consumer UVCs:** `axis_wr_driver` injects fractional-tail, bubble-stressed, or full-keep (`force_full_last_keep`) ingress streams; `axis_rd_driver` operates in either line-rate (`TREADY = 1`) or reactive backpressure/freeze mode (`ready_delay \in [0:5]` plus sustained 20-cycle freeze barriers), which directly exposed Defect D1. `axis_monitor` audits `TLAST` framing and bubble telemetry.

### C. DMA Descriptor VIP (`dma_desc_pkg`)
* **Shaped Stimulus (`dma_desc_seq_item`):** Combines tri-modal transfer length weighting ($[1:64\text{ B}]: 50\%$, $[65:512\text{ B}]: 35\%$, $[513:4096\text{ B}]: 15\%$), uniform 25% byte-offset distribution across `addr[1:0]`, collision-free in-flight `tag` allocation, and full 8-code hardware status taxonomy (`DMA_ERR_NONE`, `SLVERR`, `DECERR`, etc.).
* **Driver & Tag Telemetry:** Tracks active descriptors in `pending_cmds[tag]`, measures cycle-accurate completion latency upon `desc_status_valid`, and exports both command and status events to the scoreboard.

---

## Section IV: Integrated UVM Environment and Algorithmic Scoreboard

The three VIP packages integrate into a 6-agent subsystem environment (`dma_subsystem_env`, Fig. 3) supporting two build-time topologies: **DMA Standalone (`+define+DMA_STANDALONE`)** using active reactive AXI-MM slave VIPs, and **Subsystem Loopback (`+define+SUBSYSTEM`)** connecting to an RTL multi-port SRAM (`axi_ram.v`) with AXI-MM agents switched to passive monitoring.

![Fig. 3. Integrated UVM Subsystem Verification Topology](figures/fig3_uvm_env_topology.png)
*Fig. 3. Integrated 6-Agent UVM Subsystem Verification Topology (`dma_subsystem_env`) detailing virtual sequencer coordination, reactive agents, memory subsystem model, and TLM analysis broadcasts to the autonomous scoreboard and coverage model.*

### Autonomous 5-Stage Algorithmic Scoreboard (`dma_scoreboard.sv`)
As illustrated in Fig. 4, the scoreboard executes **14 autonomous checkers** across decoupled MM2S and S2MM pipelines:

![Fig. 4. 5-Stage Autonomous Algorithmic Scoreboard Architecture](figures/fig4_scoreboard_architecture.png)
*Fig. 4. 5-Stage Autonomous Algorithmic Scoreboard Architecture illustrating descriptor tracking, algorithmic reference datapath prediction, expected queues, real-time in-flight protocol checkers (including the Defect D1 status drain barrier), and phase zero-leak sign-off.*

1. **MM2S Data Predictor:** Intercepts `desc_rd_export`, queries the golden sparse memory range `[src_addr : src_addr + len - 1]`, applies the reference barrel-shifter alignment transform, and populates `exp_axis_queue`.
2. **MM2S Stream Comparator (`compare_mm2s_data`):** Audits actual `axis_rd_export` beats byte-for-byte (`SCB_MM2S_DATA_MATCH`), verifying intermediate `TKEEP = 4'b1111`, terminal `TLAST`, and tail `TKEEP`.
3. **S2MM Stream Ingestion & Binding:** Binds `axis_wr_export` packets to active `s2mm_queue` descriptors, latching `is_early_termination` or `is_excess_data` flags for asymmetric stream-vs-descriptor lengths.
4. **S2MM Memory Burst Comparator (`compare_s2mm_data`):** Validates `axi_wr_export` bursts against bound payloads, masking inactive lanes (`WSTRB[i] = 0`), auditing `AWADDR` progression, and checking `WLAST` alignment.
5. **Status Retirement & Zero-Leak Sign-Off:** `check_rd_status()` and `check_wr_status()` enforce tag matching, exact `bytes_transferred`, and drain-barrier ordering. In `check_phase`, the scoreboard asserts zero residual state:
   $$\text{mm2s\_queue.size()} = \text{s2mm\_queue.size()} = \text{exp\_axis\_queue.size()} = \text{exp\_axi\_wr\_queue.size()} = 0$$
   $$\text{orphan\_axis\_bytes} = \text{orphan\_axi\_bytes} = 0$$

---

## Section V: Verification Plan (vPlan) and 21-Scenario Test Suite

A structured 21-scenario vPlan (Fig. 5) partitions verification across MM2S, S2MM, and orthogonal concurrency regimes.

![Fig. 5. Complete 21-Scenario Verification Plan Test Suite Hierarchy](figures/fig5_vplan_hierarchy.png)
*Fig. 5. Complete 21-Scenario Verification Plan Test Suite Hierarchy categorizing all feature verification scenarios across MM2S Read (6 tests), S2MM Write (11 tests), and Concurrency (4 tests) suites.*

### A. MM2S Read Feature Suite (6 Scenarios)
* **Baseline & Multi-Burst (`dma_rd_nominal_test`, `dma_rd_multiburst_test`):** Validates single 16-beat bursts (`0x1000`, 64 B), 4-burst chunking (`0x1000`, 256 B) with terminal `TLAST` on beat 64, and disjoint 4 B transfers spanning upper/lower address spaces (`0x801C [8'hFF] -> 0x4004 [8'h00] -> 0x1000 [8'h01]`).
* **4KB Boundary & Alignment (`dma_rd_4kb_split_test`, `dma_rd_unaligned_test`, `dma_rd_partial_len_test`):** Proves ARM A3.4.1 clamping at `0x0FE0` (64 B and 128 B split cleanly across `0x1000`), validates barrel shifting across 6 unaligned sub-iterations (`+1/+2/+3 B` offsets at `0x1001–0x1003` for 13–15 B and `0x2001–0x2003` for 253–255 B), and checks fractional `TKEEP` (`4'b0001`, `4'b0011`, `4'b0111`) for 13–15 B transfers.
* **Sink Backpressure (`dma_rd_backpressure_test`):** Injects randomized 1–5 cycle and sustained 4-cycle `m_axis_tready` stalls across 64–128 B descriptors (`0x1000–0x4000`), exercising the `fifo_half_full_freeze` read FIFO throttle and exposing Defect D1.

### B. S2MM Write Feature Suite (11 Scenarios)
* **Baseline, B2B & Multi-Burst (`dma_wr_nominal_test`, `dma_wr_b2b_test`, `dma_wr_multiburst_test`):** Validates single 64 B bursts (`0x2000`), zero-dead-cycle `STATE_DONE` $\rightarrow$ `STATE_ADDR` pipelining plus 32-descriptor (`31 x 4 B + 1 x 256 B`) `BVALID` stall credit saturation, and 256 B plus disjoint 4 B writes across distinct address windows (`0x801C`, `0x6004`, `0x1000`).
* **4KB Split, Unaligned & Partial (`dma_wr_4kb_split_test`, `dma_wr_unaligned_test`, `dma_wr_partial_len_test`):** Confirms clamping at `0x2FE0` across `0x3000` (64 B and 128 B), validates dynamic `WSTRB` head/tail masking across `+1/+2/+3 B` offsets (`0x2001–0x2003`, 16 B; `0x3001–0x3003`, 128 B plus early-flush and 130 B/33-beat runs), and verifies fractional tails across 1–15 B transfers.
* **Stream Corner Cases (`dma_wr_early_term_test`, `dma_wr_excess_data_test`, `dma_wr_skew_test`):** Exercises premature `TLAST` truncation (single- and multi-burst under backpressure) with `WSTRB = 4'b0000` dummy padding, excess stream draining (80 B into 64 B, plus aligned 1 B and unaligned `0x2201` 8 B buffers fed by 16 B streams), and $\pm 50$-cycle descriptor-first vs. data-first skew.
* **Flow Control & Skid Saturation (`dma_wr_stream_bubble_test`, `dma_wr_backpressure_test`):** Validates `TVALID = 0` idle bubble tolerance (1–3 cycles) and deep skid/FIFO saturation under 30-cycle `WREADY` and 22-cycle `AWREADY` stalls plus 3-cycle `BVALID` latency.

### C. Orthogonal Concurrency Suite (4 Scenarios)
To avoid redundant Cartesian explosion while stressing shared physical boundaries, four orthogonal concurrency tests launch simultaneous MM2S and S2MM transfers via `fork ... join`:
1. **`dma_conc_nominal_test` (`CONC_01`):** Wire-speed full-duplex baseline (`0x1000` read, `0x2000` write, 64 B each).
2. **`dma_conc_identical_tag_test` (`CONC_02`):** Concurrent `tag = 8'hA5` on both engines, proving namespace isolation without status aliasing.
3. **`dma_conc_adjacent_addr_test` (`CONC_03`):** Contiguous non-overlapping buffers within the same 4KB page (`0x1000–0x103F` read vs. `0x1040–0x107F` write), verifying decode isolation.
4. **`dma_conc_backpressure_test` (`CONC_04`):** Asymmetric cross-backpressure (S2MM memory `AWREADY`/`WREADY`/`BVALID` stalls concurrent with MM2S stream `TREADY` jitter), proving deadlock immunity and generating worst-case switching activity for power analysis.

---

## Section VI: Coverage Model, Closure Framework, and Defect D1 Post-Mortem

### A. Tiered Functional Coverage Model (`dma_coverage.sv`)
A 12-covergroup, **172-bin** model in [`dma_coverage.sv`](file:///C:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_vip/uvm/env/dma_coverage.sv) tracks protocol invariants across four tiers:
* **Tier 1 (Descriptors, 61 bins):** `cg_dma_rd_desc` (`23/23`), `cg_dma_rd_desc_status` (`5/5`), `cg_dma_wr_desc` (`23/23`), and `cg_dma_wr_desc_status` (`10/10`) partition alignment, 4KB proximity, transfer lengths, and early/excess outcomes.
* **Tier 2 (Streams, 23 bins):** `cg_axis_rd_stream` (`15/15`, including `cp_rd_packet_beats`, `cp_rd_consec_stall`, and `fifo_half_full_freeze`) and `cg_axis_wr_stream` (`8/8`) cover packet lengths, contiguous `TKEEP` masks, bubbles, and deep stall freezes.
* **Tier 3 (AXI4 Masters, 80 bins):** `cg_dma_axi_ar_master` (`26/26`), `cg_dma_axi_r_master` (`5/5`), `cg_dma_axi_aw_master` (`27/27`, incl. `deep_aw_stall`), `cg_dma_axi_w_master` (`21/21`, incl. `cp_w_wait_states`), and `cg_dma_axi_b_master` (`1/1`) verify burst lengths (`0..15`), `INCR`/`size_4B`, phase `WSTRB`, wait states, and `LAST` framing.
* **Tier 4 (Concurrency, 8 bins):** `cg_dma_concurrency` (`8/8`) captures the four `CONC_01–04` invariants across active window, tag namespace, page locality, cross-backpressure, and fault isolation.

### B. Metric-Driven Coverage Closure & Waiver Sign-Off
Cadence IMC collates structural and functional coverage across the 21-test regression (Table I), closing at **100.0% functional coverage (172/172 bins)** and **100.0% FSM coverage (21/21)**. Instead of auto-bin inflation, coverpoints partition explicit RTL boundaries—`addr[1:0]` offsets, 4KB proximity, single- vs. multi-burst lengths, and phase `WSTRB` masks. Hardware-coupled crosses (`cross_wr_align_x_len`, `cross_wr_page_x_len`) exercise `axi_dma_wr.v` `64 - offset` slicing and shifter flush (catching an `expected_next_awaddr` scoreboard bug during closure), whereas `cg_dma_concurrency` avoids redundant single-FSM crosses across decoupled engines. Protocol traps (`exceeds_dma_burst`, `clamp_violates_4kb`, `invalid_tkeep`, `premature_wlast`, etc.) remain armed as `illegal_bins`, with `ignore_bins` scoped strictly to deferred `SLVERR`/`DECERR`/`EXOKAY` fault injection. Structural waivers exclude only compile-time parameter-dead logic (`ENABLE_UNALIGNED=1`, `AXIS_KEEP_ENABLE=1`, `AXIS_LAST_ENABLE=1`, `AXI_MAX_BURST_LEN=16`, tied sidebands, unreachable `out_fifo_full`, defensive FSM defaults, and `LEN_WIDTH=20` 1 MB upper length MSBs), closing **100% of non-error RTL blocks** (`axi_dma` combined: **97.13% Block**, **94.51% Expr**, **92.43% Toggle**, **94.69% Code Avg / 97.35% Overall Avg**). All `SLVERR`/`DECERR` handler gaps (`3` MM2S blocks, `3` S2MM blocks) remain intentionally **unwaived** as future negative fault-injection TB scope.

TABLE I. Cadence IMC Structural and Functional Coverage Closure Summary (`axi_dma`)

| Hierarchy / Dimension | Raw Hit / Total | Waived | Post-Waiver | Scope / Unwaived Residual Gap |
| :--- | :---: | :---: | :---: | :--- |
| **`axi_dma_rd_inst` Block / Expr / FSM** | 68/79 (86.08%) / 27/31 / 8/8 | 8 / 2 / 0 | **68/71 (95.77%) / 27/29 (93.10%) / 100%** | 100% non-err (3 blk, 2 expr `SLVERR`/`DECERR` unwaived) |
| **`axi_dma_wr_inst` Block / Expr / FSM** | 135/148 (91.22%) / 59/65 / 13/13 | 10 / 3 / 0 | **135/138 (97.83%) / 59/62 (95.16%) / 100%** | 100% non-err (3 blk, 2 expr `SLVERR`/`DECERR`, 1 vec unwaived) |
| **`axi_dma` Port Glue Toggle** | 277 / 463 (59.83%) | 153 | **277 / 310 (89.35%)** | 12 `SLVERR`/`DECERR` + 18 `0xA000` data + 3 static |
| **`axi_dma` Combined Block / Expr** | 203/227 (89.43%) / 86/96 (89.58%) | 18 / 5 | **203/209 (97.13%) / 86/91 (94.51%)** | 100% non-err blocks closed (6 err blocks unwaived) |
| **`axi_dma` Combined Toggle** | 1490 / 2333 (63.87%) | 721 | **1490 / 1612 (92.43%)** | 504 dead + 217 1 MB MSBs waived |
| **Combined FSM & Functional (12 CGs)** | 21/21 FSM & 172/172 FC | 0 / 0 | **100.0% FSM & 100.0% FC (172/172)** | Tier 1–4 closed (`ignore_bins` scoped to err) |

### C. Silicon Corner-Case Defect Resolved: Output Status Retirement Hazard (Defect D1)
Verification of the baseline open-source core exposed a critical protocol hazard in `axi_dma_rd.v`:
* **Root Cause:** The baseline RTL asserted `s_valid` (`m_axis_read_desc_status_valid`) on the exact clock edge of the final memory read handshake (`m_axi_rvalid && m_axi_rready && m_axi_rlast`), ignoring beats still buffered inside the internal pipeline and output registers under downstream `m_axis_tready = 0` backpressure.
* **System Failure Mode:** In a multi-core SoC, host software polling `s_valid = 1` would prematurely deallocate or overwrite the source memory buffer while tail beats remained trapped inside the DMA, causing silent data corruption.
* **Scoreboard Detection & RTL Fix:** The scoreboard checker (`check_rd_status`) flagged a fatal discrepancy whenever status retired with a non-empty `exp_axis_queue` or before `m_axis_tlast` handshaked. `axi_dma_rd.v` was rectified by anchoring status retirement to a strict pipeline drain barrier requiring `RLAST` completion, empty internal buffers, and confirmed final stream handshake (`m_axis_tvalid && m_axis_tready && m_axis_tlast`).
* **Empirical Waveform Evidence (Fig. 6):** In the baseline core (Fig. 6a, `dma_rd_backpressure_test`, Tag `0x0C` at `0x3000`), `s_valid` erroneously pulses at $t \approx 1020\text{ ns}$ upon `rlast = 1` while `tready = 0` stalls 8 of 16 beats, creating a **110 ns (18-cycle) premature retirement window** before `tlast` completes at $t \approx 1130\text{ ns}$. In the rectified core (Fig. 6b), `s_valid` remains low when `rlast` completes at $t = 245\text{ ns}$ and pulses strictly at $t = 275\text{ ns}$ synchronized to `tlast && tvalid && tready` (`s_tag = 8'h01`).

![Fig. 6a. Baseline Core Defect D1: Premature Status Pulse](figures/fig6a_status_bug_waveform.png)
*(a) Buggy Baseline Core: `s_valid` pulses prematurely at $t \approx 1020\text{ ns}$ upon `rlast = 1` while 8 beats remain stalled (`tready = 0`).*

![Fig. 6b. Rectified Core: Synchronized Stream Drain Retirement](figures/fig6b_status_fixed_waveform.png)
*(b) Rectified Core: `s_valid` remains deasserted at $t = 245\text{ ns}$ (`rlast = 1`) and pulses at $t = 275\text{ ns}$ upon stream drain.*

*Fig. 6. Silicon Corner-Case Defect D1 Waveform Timing Comparison: (a) Premature Status Retirement in Baseline Core, and (b) Synchronized Stream Drain Retirement in Rectified Core.*

---

## Section VII: Logic Synthesis and Hardware Implementation Results

### A. Cadence Genus Synthesis Methodology
The rectified DMA RTL was synthesized in **Cadence Genus 20.11** targeting the **Generic Standard-Cell CMOS Library (`tech.lib`)** under nominal conditions ($V_{DD} = 1.1\text{ V}$, $T = 25^\circ\text{C}$), constrained at $T_{clk} = 6.000\text{ ns}$ ($F_{clk} = 166.67\text{ MHz}$), 20% I/O delays ($1.200\text{ ns}$), and automatic clock-gating (Table II).

TABLE II. Cadence Genus Logic Synthesis Implementation Summary (`tech.lib`)

| Parameter / Metric | Synthesis Value | Unit / Note |
| :--- | :---: | :--- |
| **Target Technology Library** | Generic Standard-Cell (`tech.lib`) | Cadence Educational Kit |
| **Target Clock Frequency ($F_{clk}$)** | **166.67** | MHz ($T_{clk} = 6.000\text{ ns}$) |
| **Worst / Total Negative Slack** | **+0.836 / 0.000** | ns (+836.1 ps setup slack, 13.9% margin) |
| **Maximum Frequency ($F_{\max}$)** | **193.65** | MHz ($T_{\min} = 5.164\text{ ns}$) |
| **Cell Count / Silicon Area** | **30,749 / 54,612** | Cells / $\mu\text{m}^2$ (**54.61 kGE** NAND2-eq) |
| **Dynamic / Leakage / Total Power** | **150.86 / 0.84 / 151.70** | mW (Peak full-duplex switching) |
| **DRVs / Unmapped Latches** | **0 / 0** | Clean pure-synchronous netlist |

The critical path ($5.164\text{ ns}$) traverses the S2MM write skid buffer control, unaligned write barrel shifter, and combinational `WSTRB` synthesizer to the `m_axi_wdata`/`m_axi_wstrb` output flops, retaining 13.9% timing headroom for physical place-and-route.

### B. Comparative Evaluation
Table III contrasts this work against the pre-audit baseline core, a published UVM-harness AXI DMA testbench [1], and commercial scatter-gather AXI DMA IP [2].

TABLE III. Comparison with Baseline Core, Published UVM Testbench, and Commercial AXI DMA IP

| Feature / Metric | This Work (Rectified) | Baseline Core (Pre-Audit) | UVM Harness TB [1] | AMD/Xilinx AXI DMA [2] |
| :--- | :---: | :---: | :---: | :---: |
| **Architecture** | Full-Duplex Decoupled | Full-Duplex (Defect D1) | AXI DMA Memory System | Scatter-Gather / Direct Duplex |
| **4KB Boundary Clamp** | Hardware Auto-Clamp | Hardware Auto-Clamp | Bus Protocol Checked | Hardware Auto-Split |
| **Unaligned Shifting** | Hardware Barrel Shift | Hardware Barrel Shift | Testbench Checked | Optional Data Re-alignment |
| **Verification Basis** | UVM 1800.2 (6 Agents, 21 Tests) | Directed Unit TB | UVM Harness (Port Coercion) | Proprietary IP Regression |
| **Coverage Model** | **172 Bins (100%), 97.13% Blk** | Not Reported | Code Coverage Improved | Not Disclosed |
| **Synthesis / Freq / Area** | Generic CMOS / 166.67 MHz / 54.61 kGE | Unaudited | N/A (Verification Focus) | FPGA Soft IP (Config-Dep.) |

---

## Section VIII: Conclusion and Future Scope

This paper presented the microarchitectural audit, layered UVM 1800.2 verification infrastructure, and logic synthesis of a full-duplex AXI4 DMA subsystem. Combining three reusable VIP packages, a 6-agent dual-topology environment, a 14-checker 5-stage algorithmic scoreboard, a 21-scenario vPlan, and a 4-class orthogonal concurrency suite, the methodology achieved **100.0% functional coverage (172/172 bins)**, **100.0% FSM coverage (21/21)**, and **97.13% post-waiver block coverage (94.51% expression, 92.43% toggle)** while exposing and rectifying a critical premature status retirement hazard (Defect D1) and timing-closing at 166.67 MHz (+836.1 ps slack, 54.61 kGE, 150.86 mW) in Cadence Genus. Future work will extend the architecture to Scatter-Gather descriptor prefetching, 64/128-bit datapath scaling, and AXI slave `SLVERR`/`DECERR` negative fault injection with autonomous hardware recovery.

---

## Section IX: Codebase Architecture and Double-Blind Compliance

To support open-source reproducibility without violating IEEE double-blind review policy, all institutional identifiers and repository URLs are omitted from this submission draft and archived for camera-ready restoration. The codebase is partitioned across two decoupled repositories: `axi4_rtl` (synthesizable `axi_dma.v`, `axi_dma_rd.v`, `axi_dma_wr.v` with Defect D1 drain-barrier fix, `axi_ram.v`, and Genus `synth.tcl`/SDC scripts) and `axi4_vip` (standalone `axi_mm_pkg`, `axis_pkg`, `dma_desc_pkg`, `dma_subsystem_env`, `dma_scoreboard.sv`, `dma_coverage.sv`, and the 21-test Makefile regression flow).

---

## Acknowledgment

*[Omitted for Double-Blind Review. Complete funding, mentorship, and laboratory acknowledgments will be restored in the camera-ready manuscript.]*

---

## References

1. Anjali and J. P. Anita, "AXI based DMA Memory System Testbench Architecture Using UVM Harness Technique," in *Proc. 9th Int. Conf. Advances in Computing and Communication (ICACC)*, 2019, doi: 10.1109/ICACC48162.2019.8986181.
2. AMD/Xilinx, *AXI DMA v7.1 LogiCORE IP Product Guide (PG021)*, Advanced Micro Devices, Inc.
3. ARM Limited, *AMBA AXI and ACE Protocol Specification: AXI3, AXI4, and AXI4-Lite, ACE and ACE-Lite*, ARM IHI 0022H, Oct. 2021.
4. ARM Limited, *AMBA 4 AXI4-Stream Protocol Specification*, ARM IHI 0051B, Mar. 2020.
5. IEEE Standard Association, *IEEE Standard for Universal Verification Methodology Language Reference Manual*, IEEE Std 1800.2-2020, Sep. 2020.
6. S. Sutherland, B. David, and P. Flake, *SystemVerilog for Design: A Guide to Using SystemVerilog for Hardware Design and Modeling*, 2nd ed. Norwell, MA: Springer, 2006.
7. J. Bergeron, *Writing Testbenches using SystemVerilog*, New York: Springer, 2006.
8. Cadence Design Systems, *Cadence Genus Synthesis Solution User Guide*, Product Version 20.11, San Jose, CA, 2020.
9. Cadence Design Systems, *Cadence Xcelium Logic Simulator & Integrated Metrics Center (IMC) Reference Manual*, Product Version 20.09, San Jose, CA, 2020.
