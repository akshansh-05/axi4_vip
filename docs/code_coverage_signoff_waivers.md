# AXI4 Full-Duplex DMA Code Coverage Sign-Off & Waiver Registry (Cadence IMC)

**Scope:** Structural Code Coverage Audit & Sign-Off (`Block`, `Expression`, `Toggle`) across `axi_dma` (`axi_dma_rd_inst`, `axi_dma_wr_inst`, and top-level `axi_dma`)  
**Functional Coverage Baseline:** **100.0% (`172 / 172` bins across 12 covergroups)** — Closed  
**Tooling:** Cadence Xcelium + Cadence Integrated Metrics Center (IMC)

---

## 1. Raw vs. Waived Coverage Summary Dashboard

| Module Instance | Overall Avg (Raw $\rightarrow$ Waived) | Code Avg (Raw $\rightarrow$ Waived) | Block Coverage (Raw $\rightarrow$ Waived) | Expression Coverage (Raw $\rightarrow$ Waived) | Toggle Coverage (Raw $\rightarrow$ Ex-Dead+1MB Waived) | Audit Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`axi_dma` (Top Hierarchy Combined)** | — | — | `203/227 (89.43%)` $\rightarrow$ **`203/209 (97.13%)`** | `86/96 (89.58%)` $\rightarrow$ **`86/91 (94.51%)`** *(`86/92 = 93.48%` strict)* | `1490/2333 (63.87%)` $\rightarrow$ **`1490/1612 (92.43%)`** | **FSM: `9/9` states, `12/12` trans (`100%`)** |
| **`axi_dma` (Local Port Glue)** | — | — | *(No local blocks)* | *(No local exprs)* | `277/463 (59.83%)` $\rightarrow$ **`277/310 (89.35%)`** | **Closed** |
| **`axi_dma.axi_dma_rd_inst`** | `88.97%` $\rightarrow$ **`96.28%`** | `77.93%` $\rightarrow$ **`92.56%`** | `68/79 (86.08%)` $\rightarrow$ **`68/71 (95.77%)`** *(3 `SLVERR`/`DECERR` unwaived)* | `27/31 (87.10%)` $\rightarrow$ **`27/29 (93.10%)`** *(2 `SLVERR`/`DECERR` unwaived)* | `548/904 (60.62%)` $\rightarrow$ **`548/617 (88.82%)`** *(22 `SLVERR`/`DECERR` + 46 `0xA000` + 1 `en` unwaived)* | **MM2S Locked (`FSM 8/8 = 100%`)** |
| **`axi_dma.axi_dma_wr_inst`** | `91.80%` $\rightarrow$ **`98.35%`** | `83.61%` $\rightarrow$ **`96.69%`** | `135/148 (91.22%)` $\rightarrow$ **`135/138 (97.83%)`** *(3 `SLVERR`/`DECERR` unwaived)* | `59/65 (90.77%)` $\rightarrow$ **`59/62 (95.16%)`** *(`59/63 = 93.65%` strict; 2 `SLVERR`/`DECERR` unwaived)* | `665/966 (68.84%)` $\rightarrow$ **`665/685 (97.08%)`** *(18 `SLVERR`/`DECERR` + 2 `en`/`abort` unwaived)* | **S2MM Closed (`FSM 13/13 = 100%`)** |

> *Notes: Figures in the table are populated strictly from verified Cadence IMC screenshots/reports as each module and metric is inspected.*

---

## 2. Classification Taxonomy for Uncovered Items

1. **`STATIC_PARAM_DEAD_CODE` (Legitimate Waiver):** Verilog `else`/`generate` branches or width-clamped paths controlled by compile-time elaboration `parameter`s fixed in this IP build (e.g., `ENABLE_UNALIGNED = 1`, `ENABLE_SG = 0`, `AXI_DATA_WIDTH = 32`, `AXI_MAX_BURST_LEN = 16`). Cannot be altered by runtime stimulus.
2. **`FSM_DEFENSIVE_DEFAULT` (Legitimate Waiver):** Implicit or explicit `default:` case arms when all legal binary encodings of a state register are already covered by explicit `case` items (e.g., 1-bit `[0:0]` state registers with states `0` and `1`).
3. **`IMPOSSIBLE_BOOLEAN_COMBO` (Legitimate Waiver):** Mutually exclusive or invariant-protected sub-expressions in Expression coverage that upstream FSM handshakes or combinational invariants forbid simultaneously.
4. **`DEFERRED_FAULT_INJECTION` (Unwaived — Honest TB Scope Gap):** Reachable error-response datapath logic (`SLVERR`, `DECERR`, `EXOKAY`) **kept uncovered (not waived)** because the current AXI-MM slave VIP only drives `AXI_RESP_OKAY` (`2'b00`) without error-injection/response checking. Explicitly documented as a fillable testbench gap rather than masked as 100%.
5. **`TIED_OFF_SIDEBAND_OR_CONST_ADDR` (Legitimate Waiver):** Statically tied-off AXI-Stream sidebands (`TID`, `TDEST`, `TUSER`), unused upper address bits above the DMA test address window, or constant MSBs of burst/length counters.
6. **`TEST_GAP_ACTIONABLE` (Requires Stimulus):** Reachable RTL logic or corner combination missed by current tests; targeted for closure before sign-off.

---

## 3. Module 1: `axi_dma.axi_dma_rd_inst` (`axi_dma_rd.v`)

> **Line Mapping Note:** In the compiled IMC source view for `axi_dma_rd.v`, line numbers are `-38` lines relative to the commented workspace file [`axi_dma_rd.v`](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v). Both IMC and workspace lines are recorded below.

### 3.1 Block Coverage (`68 / 79 = 86.08%` Raw $\rightarrow$ `68 / 71 = 95.77%` After Dead-Code Waivers — **COMPLETE**)

| IMC Block # | IMC Line | Workspace Line | Block Type | Score (Raw) | RTL Construct / Code | Classification | Detailed Engineering Justification (Why Dead / Scoped / Actionable) | Sign-Off Decision |
| :---: | :---: | :---: | :--- | :---: | :--- | :--- | :--- | :--- |
| **#5** | `306` | `344` | `false part of` | `0` | `end else begin` of `if (ENABLE_UNALIGNED)` (FSM1 `AXI_STATE_IDLE` aligned-mode address masking) | `STATIC_PARAM_DEAD_CODE` | `ENABLE_UNALIGNED` is a compile-time `parameter` hardcoded to `1` ([`axi_dma_rd.v#L75`](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L75)). Because parameters are static elaboration constants, the `else` branch (`// Aligned mode: mask address to word boundary`) is stripped/unreachable under any runtime stimulus. | **Waived (Exclude)** |
| **#8** | `323` | `361` | `false part of` | `0` | `end else begin` of `if (ENABLE_UNALIGNED)` (`axis_cmd_input_cycle_count_next`) | `STATIC_PARAM_DEAD_CODE` | Same compile-time parameterization (`ENABLE_UNALIGNED = 1`); the non-unaligned input beat countdown branch cannot execute in this configuration. | **Waived (Exclude)** |
| **#21** | `360` | `398` | `false part of` | `0` | `end else begin` of `if (ENABLE_UNALIGNED)` (`m_axi_arlen_next` calculation) | `STATIC_PARAM_DEAD_CODE` | Same compile-time parameterization (`ENABLE_UNALIGNED = 1`); aligned-only `ARLEN` branch is dead code in this build. | **Waived (Exclude)** |
| **#26** | `295` | `333` | `implicit default` | `0` | `case (axi_state_reg)` implicit default branch | `FSM_DEFENSIVE_DEFAULT` | `axi_state_reg` is declared as a 1-bit register `reg [0:0]` ([`axi_dma_rd.v#L213`](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L213)) with explicit case items for both `AXI_STATE_IDLE = 1'd0` and `AXI_STATE_START = 1'd1`. Both binary encodings are 100% covered, leaving the implicit `default` structurally unreachable in simulation. | **Waived (Exclude)** |
| **#28** | `396` | `434` | `true part of` | `0` | `if (rresp_next == AXI_RESP_SLVERR)` | `DEFERRED_FAULT_INJECTION` | Reachable RTL error-mapping path (`SLVERR = 2'b10` -> `m_axis_read_data_error_int`). Kept **uncovered** because the current AXI-MM VIP/scoreboard stack drives/predicts `AXI_RESP_OKAY` only; this gap can be closed directly by adding negative error-response injection (`RRESP = SLVERR`) from the TB. | **Keep Uncovered (TB Gap Note)** |
| **#30** | `398` | `436` | `true part of` | `0` | `else if (rresp_next == AXI_RESP_DECERR)` | `DEFERRED_FAULT_INJECTION` | Reachable RTL error-mapping path (`DECERR = 2'b11` -> `m_axis_read_data_error_int`). Kept **uncovered**; fillable by adding `RRESP = DECERR` error injection and status-error prediction in TB/scoreboard. | **Keep Uncovered (TB Gap Note)** |
| **#33** | `425` | `463` | `true part of` | `0` | `if (m_axi_rready && m_axi_rvalid && (m_axi_rresp == AXI_RESP_SLVERR \|\| m_axi_rresp == AXI_RESP_DECERR))` | `DEFERRED_FAULT_INJECTION` | Reachable RTL error-latch condition during `R` channel handshake. Kept **uncovered**; fillable by driving `SLVERR`/`DECERR` on `m_axi_rresp` from the AXI-MM slave VIP. | **Keep Uncovered (TB Gap Note)** |
| **#38** | `438` | `476` | `false part of` | `0` | `else` of `if (ENABLE_UNALIGNED)` (`offset_next = 0;`) | `STATIC_PARAM_DEAD_CODE` | Same compile-time parameterization (`ENABLE_UNALIGNED = 1` at [`axi_dma_rd.v#L75`](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L75)); aligned-only zero-offset override cannot execute. | **Waived (Exclude)** |
| **#46** | `472` | `510` | `implicit else` | `0` | `implicit else` of `if (input_active_reg)` inside `if (ENABLE_UNALIGNED && first_cycle_reg && bubble_cycle_reg)` | `IMPOSSIBLE_BOOLEAN_COMBO` | **State-Invariant Dead Code (`first_cycle_reg == 1 => input_active_reg == 1`):** `AXIS_STATE_IDLE` sets both `input_active_next = 1'b1` ([L489](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L489)) and `first_cycle_next = 1'b1` ([L491](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L491)) together. On the first beat handshake in `AXIS_STATE_READ`, both datapath branches clear `first_cycle_next = 1'b0` ([L515](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L515), [L531](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L531)). Because entering line `509` (`IMC 471`) requires `first_cycle_reg == 1'b1`, `input_active_reg` is guaranteed `1'b1` here; its `implicit else` (`input_active_reg == 0`) is mathematically unreachable. | **Waived (Exclude)** |
| **#53** | `487` | `525` | `implicit else` | `0` | `implicit else` of `if (output_active_reg)` in `AXIS_STATE_READ` | `IMPOSSIBLE_BOOLEAN_COMBO` | **State-Invariant Dead Code (`axis_state_reg == AXIS_STATE_READ => output_active_reg == 1`):** `AXIS_STATE_IDLE` sets `output_active_next = 1'b1` ([L490](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L490)) and `output_last_cycle_next = (output_cycle_count_next == 0)` ([L488](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L488)). While in `AXIS_STATE_READ`, `output_active_next` becomes `0` (`output_cycle_count_reg == 0`) only on the exact same cycle `output_last_cycle_reg == 1` triggers `axis_state_next = AXIS_STATE_IDLE` ([L538-L547](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L538-L547)), exiting `AXIS_STATE_READ` immediately before the `0` takes effect in another read beat. | **Waived (Exclude)** |
| **#61** | `431` | `469` | `implicit default` | `0` | `case (axis_state_reg)` implicit default branch | `FSM_DEFENSIVE_DEFAULT` | `axis_state_reg` is declared as a 1-bit register `reg [0:0]` ([`axi_dma_rd.v#L220`](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L220)) with explicit case items for both `AXIS_STATE_IDLE = 1'd0` (#36) and `AXIS_STATE_READ = 1'd1` (#42). Both binary encodings are 100% covered, making the implicit `default` structurally unreachable. | **Waived (Exclude)** |

**`axi_dma_rd_inst` Block Closure Summary:** `68 / 79` (`86.08%`) raw. Waiving only the `8` structurally unreachable dead-code blocks (`#5, #8, #21, #26, #38, #46, #53, #61`) yields **`68 / 71 (95.77%)` effective reachable Block coverage**. The remaining `3` uncovered blocks (`#28, #30, #33` — `4.23%`) are deliberately **kept unwaived** as an honest, documented testbench scope gap that can be closed by extending the AXI-MM slave VIP and scoreboard to inject and verify `SLVERR`/`DECERR` responses. Remaining blocks `#62–#79` are all `100%` covered (`Score = 1`).

### 3.2 Expression Coverage (`27 / 31 = 87.10%` Raw $\rightarrow$ `27 / 29 = 93.10%` After Dead-Code Waivers — **COMPLETE**)

*Note: Expressions `#1` (`300`, `3/3`), `#2` (`340`, `2/2`), `#5` (`466`, `4/4`), `#6` (`471`, `3/3`), `#8` (`654`, `4/4`), and `#9` (`670`, `4/4`) are all **`100%` covered**. Only **`#3`, `#4`, and `#7`** have uncovered truth-table rows.*

| Expr # | IMC Line | Workspace Line | Expression | Covered / Total | Missing Row(s) | Classification | Detailed Engineering Justification | Sign-Off Decision |
| :---: | :---: | :---: | :--- | :---: | :--- | :--- | :--- | :--- |
| **#3** | `342` | `380` | `(((addr_reg & 12'hfff) + (op_word_count_reg & 12'hfff)) >> 12 != 0) \|\| (op_word_count_reg >> 12 != 0)` | `2 / 3 (66.67%)` | Row `1`: `T1=-, T2=1` (`op_word_count_reg >> 12 != 0`, i.e., `>= 4096`) | `STATIC_PARAM_DEAD_CODE` | Enclosing `if` guard at IMC `340` ([L378](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L378)) requires `op_word_count_reg <= AXI_MAX_BURST_SIZE - (addr_reg & OFFSET_MASK) \|\| AXI_MAX_BURST_SIZE >= 4096`. Because `AXI_MAX_BURST_LEN = 16` and `AXI_STRB_WIDTH = 4` fix `AXI_MAX_BURST_SIZE = 64 < 4096`, entering IMC `342` forces `op_word_count_reg <= 64`, so `op_word_count_reg >> 12` is unconditionally `0` (`T2` can never be `1`). | **Waived (Exclude Row 1)** |
| **#4** | `425` | `463` | `(m_axi_rready && m_axi_rvalid) && ((m_axi_rresp == AXI_RESP_SLVERR) \|\| (m_axi_rresp == AXI_RESP_DECERR))` | `3 / 5 (60.0%)` | Row `1`: `T1=1, T2=1, T4=1` (`DECERR`); Row `2`: `T1=1, T2=1, T3=1` (`SLVERR`) | `DEFERRED_FAULT_INJECTION` | Same reachable RTL `RRESP` error-latch condition as Block `#33`. Kept **uncovered** (not waived) because current AXI-MM VIP drives only `AXI_RESP_OKAY`; fillable by adding `SLVERR`/`DECERR` slave response injection + scoreboard error prediction. | **Keep Uncovered (TB Gap Note)** |
| **#7** | `641` | `679` | `!out_fifo_full && m_axis_read_data_tvalid_int` | `2 / 3 (66.67%)` | Row `3`: `T1=1, T2=-` (`out_fifo_full == 1`) | `IMPOSSIBLE_BOOLEAN_COMBO` | **Architectural Skid Margin (`OUTPUT_FIFO_ADDR_WIDTH = 5` $\rightarrow$ 32 entries, throttled at 16):** `m_axis_read_data_tready_int = !out_fifo_half_full_reg` ([L663](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L663)) asserts internal backpressure once FIFO occupancy hits `16` (`2^4`, [L676](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L676)). Because `m_axi_rready_next` immediately drops to `0` when `tready_int == 0` ([L502](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_rd.v#L502)), at most 1–2 in-flight beats can enqueue after `half_full` trips (peak occupancy $\le 19 \ll 32$). Thus `out_fifo_full == 1` (32 entries) is structurally unreachable. | **Waived (Exclude Row 3)** |

**`axi_dma_rd_inst` Expression Closure Summary:** `27 / 31` (`87.10%`) raw. Waiving only the `2` unreachable dead conditions (`#3 Row 1`, `#7 Row 3`) yields **`27 / 29 (93.10%)` effective reachable Expression coverage**. The remaining `2` uncovered conditions (`#4 Rows 1 & 2` — `6.90%`) are deliberately **kept unwaived** as the same `SLVERR`/`DECERR` testbench scope gap.

### 3.3 Toggle Coverage (`548 / 904 = 60.62%` Raw; Up `+98` Bits From `450 / 904 = 49.78%`; Exact `356` Remaining Uncovered Bits)

| Category | Signals & Exact Remaining Uncovered Bit Ranges | Uncovered Bits | Classification | Engineering Justification / Action |
| :--- | :--- | :---: | :--- | :--- |
| **1. Disabled Stream Sidebands** | `s_axis_read_desc_{id[7:0],dest[7:0],user}`, `axis_cmd_axis_{id,dest,user}_{next,reg}`, `axis_{id,dest,user}_{next,reg}`, `m_axis_read_data_{tid,tdest,tuser}{,_int,_reg}` | **`136`** | `TIED_OFF_SIDEBAND_OR_CONST_ADDR` | **Waive:** `AXIS_ID_ENABLE=0`, `AXIS_DEST_ENABLE=0`, `AXIS_USER_ENABLE=0` (`tb_top.sv#L178-L183`) tie sidebands permanently `0` across all stages. |
| **2. Hardwired AXI4 Constants** | `m_axi_arid[7:0]`, `m_axi_rid[7:0]`, `m_axi_arsize[2:0]`, `m_axi_arburst[1:0]` | **`21`** | `TIED_OFF_SIDEBAND_OR_CONST_ADDR` | **Waive:** Single-ID (`ARID=0`), fixed 4B beat (`ARSIZE=3'b010`), fixed `INCR` (`ARBURST=2'b01`) master (`axi_dma_rd.v#L299-L303`). |
| **3. Burst & Length Parameter MSBs (`DEAD`)** | `m_axi_arlen{,_reg,_next}[7:4]` (`12`), `tr_word_count_{next,reg}[19:7]` (`26`) | **`38`** | `STATIC_PARAM_DEAD_CODE` | **Waive:** `AXI_MAX_BURST_LEN=16` bounds `ARLEN` to `0..15` and `tr_word_count` to `1..64 B`; MSBs are mathematically constant `0`. |
| **4. Other Architectural Constants** | `out_fifo_full` (`1`), `axis_cmd_bubble_cycle_{next,reg}` (`2`), `m_axis_read_data_tkeep{,_int,_reg}[0]` (`3`), `rst` (`1`, `1->0` only) | **`7`** | `STATIC_PARAM_DEAD_CODE` / `IMPOSSIBLE_BOOLEAN_COMBO` | **Waive:** `out_fifo_full` dead under 16-entry half-full guard; `bubble_cycle` permanently `1` after first descriptor (`4-(addr&3) > 0`); `tkeep[0]` always `1` under packed AXI4-Stream; `rst` deasserts once at startup. |
| **5. `LEN_WIDTH=20` Ceiling MSBs (`> 256 B`)** | `s_axis_read_desc_len[19:9]` (`11`), `op_word_count_{next,reg}[19:9]` (`22`), `axis_cmd_{input,output}_cycle_count_{next,reg}[18:6]` (`52`) | **`85`** | `STATIC_PARAM_DEAD_CODE` *(Scope Bound)* | **Waive (1 MB Parameter Ceiling):** `LEN_WIDTH=20` allows 1 MB transfers (`CYCLE_COUNT_WIDTH=19`), whereas verification plan caps single-descriptor test lengths at `256 B`. |
| **6. Error-Response Bits (`SLVERR`/`DECERR`)** | `m_axi_rresp[1:0]` (`2`), `rresp_{next,reg}[1:0]` (`4`), `m_axis_read_data_error_{int,reg}[3:0]` (`8`), `m_axis_read_desc_status_error{,_reg}[3:0]` (`8`) | **`22`** | `DEFERRED_FAULT_INJECTION` | **Keep Uncovered (TB Gap Note):** VIP drives `AXI_RESP_OKAY` only; closed in future fault-injection suite. |
| **7. Static `enable` Pin** | `enable` (`1`, rise-only) | **`1`** | `TIED_OFF_SIDEBAND_OR_CONST_ADDR` *(Config Pin)* | **Waive (Static Enable Mode):** Tied `read_enable = 1` in active DMA verification runs. |
| **8. Slave Memory Read Pattern Upper/Fixed Bits** | `m_axi_rdata[30,28:16]` (`14`), `save_axi_rdata_reg[31:16]` (`16`), `shift_axi_rdata[25,16,1,0]` (`4`), `m_axis_read_data_tdata{,_int,_reg}[25,16,1,0]` (`12`) | **`46`** | `TIED_OFF_SIDEBAND_OR_CONST_ADDR` *(Deterministic TB Memory Pattern)* | Reactive slave drives deterministic `32'hA000_0000 \| ((addr+4i)&16'hFFFF)`; lower bits `[15:0]` mostly toggled (including `[15:14]` via `0x801C`/`0x4004`), while upper `0xA000` prefix stays constant unless randomized in slave+scoreboard. |

**Closed Actionable Toggle Items (`+98` Bits Total — `450 -> 548`):**
- **`+6` bits via `dma_rd_backpressure_test.sv` (`450 -> 456`):** `out_fifo_half_full_reg`, `m_axis_read_data_tready_int`, plus 4 FIFO/pipeline handoff bits triggered by the `128 B` / `25`-cycle `TREADY` freeze.
- **`+92` bits via `dma_rd_multiburst_test.sv` (`456 -> 548`):** Closed `axis_cmd_{input,output}_cycle_count_{next,reg}[5:0]` (`24`), `m_axi_arlen{,_reg}[2:0]` (`6`), all tag bits (`41`), all directed address bits `[15:14,4:2]` (`22`), plus `3` upper `rdata`/`save_axi_rdata_reg[15:14]` bits (less `4` overlap bits already hit in `456`), achieving **100% closure** on items `8a–8d`.

**`axi_dma_rd_inst` Toggle Closure Summary (`904` Total Bits = `548` Covered + `356` Uncovered):**
- **Raw Toggle Coverage:** **`548 / 904 (60.62%)`**
- **Excluding Pure Structurally Constant/Dead Bits (`202` bits = Items 1–4):** **`548 / 702 (78.06%)`**
- **Excluding Dead + Unused `LEN_WIDTH=20` 1 MB Ceiling MSBs (`287` bits = Items 1–5):** **`548 / 617 (88.82%)`**
- **Excluding All Parameter/TB-Pattern/Static-Tie Waivers (`334` bits = Items 1–5, 7, 8), Leaving Only `22` Unwaived `SLVERR`/`DECERR` Error Bits:** **`548 / 570 (96.14%)`** *(conservative sign-off retains `548 / 617 = 88.82%` or `548 / 702 = 78.06%` to keep deterministic `rdata` pattern visible).*

---

## 4. Module 2: `axi_dma.axi_dma_wr_inst` (`axi_dma_wr.v`)

> **Line Mapping Note:** In the compiled IMC source view for `axi_dma_wr.v`, line numbers are `-39` lines relative to [`axi_dma_wr.v`](file:///c:/Users/admin/OneDrive/Desktop/axi_vip_project/axi4_rtl/axi_master_rtl/axi_dma_wr.v).

### 4.1 Block Coverage (`135 / 148 = 91.22%` Raw $\rightarrow$ `135 / 138 = 97.83%` After Dead-Code Waivers — **COMPLETE**)

#### A. Dead Code / Parameter & Invariant Waivers (`10` Blocks $\rightarrow$ Waivable)
- **Static Parameter Dead Code (`8` blocks — `STATIC_PARAM_DEAD_CODE`):**
  - **#4 (`IMC 316` / `L355`)**: `else if (!AXIS_LAST_ENABLE)` (`AXIS_LAST_ENABLE = 1`)
  - **#14 (`IMC 424` / `L463`)**: `else` of `if (ENABLE_UNALIGNED)` in `STATE_IDLE` (`ENABLE_UNALIGNED = 1`)
  - **#27 (`IMC 471` / `L510`)**: `else` of `if (ENABLE_UNALIGNED)` `output_cycle_count_next` (`ENABLE_UNALIGNED = 1`)
  - **#34 (`IMC 478` / `L517`)**: `implicit else` of `if (ENABLE_UNALIGNED)` (`ENABLE_UNALIGNED = 1`)
  - **#59 (`IMC 559` / `L598`)**: `else` of `if (AXIS_KEEP_ENABLE)` (`AXIS_KEEP_ENABLE = 1`)
  - **#73 (`IMC 584` / `L623`)**: `implicit else` of `if (AXIS_KEEP_ENABLE)` (`AXIS_KEEP_ENABLE = 1`)
  - **#79 (`IMC 609` / `L648`)**: `implicit else` of `if (AXIS_KEEP_ENABLE)` (`AXIS_KEEP_ENABLE = 1`)
  - **#91 (`IMC 669` / `L708`)**: `else` of `if (AXIS_LAST_ENABLE)` (`AXIS_LAST_ENABLE = 1`)
- **FSM Defensive Default (`1` block — `FSM_DEFENSIVE_DEFAULT`):**
  - **#110 (`IMC 411` / `L450`)**: `case (state_reg)` `implicit default` (`5/5` states `000..100` & `8/8` transitions covered `100%`).
- **State-Invariant Dead Code (`1` block — `IMPOSSIBLE_BOOLEAN_COMBO`):**
  - **#96 (`IMC 689` / `L728`)**: `if (input_active_reg)` inside `STATE_FINISH_BURST`. Entering `STATE_FINISH_BURST` (`L666`) requires `shift_axis_tlast == 1` (`L589`), which means `s_axis_write_data_tlast` already asserted (either same cycle via `L583` setting `input_active_next = 1'b0`, or prior cycle when `shift_axis_extra_cycle_reg` latched at `L865`). Hence `input_active_reg` is always `0` in `STATE_FINISH_BURST`.

#### B. Deferred Fault-Injection Paths (`3` Blocks — **Keep Uncovered / TB Scope Gap**)
- **#9 (`IMC 405` / `L444`)**: `if (m_axi_bready && m_axi_bvalid && (m_axi_bresp == AXI_RESP_SLVERR || m_axi_bresp == AXI_RESP_DECERR))`
- **#114 (`IMC 749` / `L788`)**: `if (bresp_next == AXI_RESP_SLVERR)`
- **#116 (`IMC 751` / `L790`)**: `else if (bresp_next == AXI_RESP_DECERR)`
*(All three are reachable RTL `BRESP` error-handling paths left unwaived because the current TB does not inject `SLVERR`/`DECERR` responses.)*

**`axi_dma_wr_inst` Block Closure Summary (`+11` Closed via S2MM Scenarios 1–4b — `124 -> 135 / 148`):**
- Closed **`100%` of all non-error RTL blocks (`135 / 138 = 97.83%` post-waiver)**: `#39` (`dma_wr_backpressure_test`), `#71` (`dma_wr_multiburst_test`), `#77, #101` (`dma_wr_early_term_test`), `#64, #66, #67, #68` (`dma_wr_partial_len_test`), and `#86, #105, #109` (`dma_wr_excess_data_test`). Only the `3` `SLVERR`/`DECERR` error blocks (`2.17%`) remain unwaived.

### 4.2 Expression Coverage (`59 / 65 = 90.77%` Raw $\rightarrow$ `59 / 62 = 95.16%` After Dead-Code Waivers [`59 / 63 = 93.65%` Strict] — **COMPLETE**)

- **Dead Code / Impossible Protocol Combos (`3` rows — Waivable):**
  - **Expr #5.1 (`IMC 450` / `L489`) Row `5.1.1`**: `(op_word_count_reg >> 12) != 0` inside single-burst guard (`AXI_MAX_BURST_SIZE = 64 < 4096` forces `op_word_count_reg <= 64`, `STATIC_PARAM_DEAD_CODE`).
  - **Expr #19.1 (`IMC 912` / `L951`) Row `19.1.3`**: `out_fifo_full == 1` (`32` entries) unreachable under half-full `16`-entry backpressure (`IMPOSSIBLE_BOOLEAN_COMBO`).
  - **Expr #14.1 (`IMC 568` / `L607`) Row `14.1.2`**: `shift_axis_tkeep == 4'b0000` (`IMPOSSIBLE_BOOLEAN_COMBO`: legal AXI4-Stream packets never drive zero-keep valid beats; already flagged `illegal_bins` in functional coverage).
- **Deferred Fault Injection (`2` rows — Keep Uncovered):**
  - **Expr #2.1 (`IMC 405` / `L444`) Rows `2.1.1`, `2.1.2`**: `m_axi_bresp == AXI_RESP_SLVERR / DECERR` during `B` handshake.
- **Unaligned-Partial Bitmask Residual (`1` row — Kept Unwaived / IMC Vector Scoring):**
  - **Expr #14.1 (`IMC 568` / `L607`) Row `14.1.3`**: IMC vector reduction on constant-masked bitwise `&` (`~({AXI_STRB_WIDTH{1'b1}} >> (4 - last_cycle_offset_reg)) == 0`), even though both outcomes of line `568` (`Blocks #63 & #66`) are `100%` covered.
- **Closed Expression Rows (`+9` Closed — `50 -> 59 / 65`):** `#8.1.3` (`dma_wr_backpressure_test`), `#13.1.1` (`dma_wr_early_term_test`), `#7.1.1, #9.1.2` (`dma_wr_unaligned_test`), `#15.1.1, #15.1.2` (`dma_wr_excess_data_test`), and `#8.1.2, #17.1.4, #18.1.3` (`dma_wr_b2b_test`).

### 4.3 Toggle Coverage (`665 / 966 = 68.84%` Raw $\rightarrow$ `665 / 685 = 97.08%` Ex-Dead+1MB — Exact `301` Remaining Uncovered Bits)

| Category | Signals & Exact Remaining Uncovered Bit Ranges | Uncovered Bits | Classification | Action |
| :--- | :--- | :---: | :--- | :--- |
| **1. Disabled Stream Sidebands** | `m_axis_write_desc_status_{id,dest,user}{,_reg,_next}`, `s_axis_write_data_{tid,tdest,tuser}`, `axis_{id,dest,user}_{reg,next}`, `status_fifo_wr_{id,dest,user}` | **`119`** | `TIED_OFF_SIDEBAND_OR_CONST_ADDR` | **Waive** |
| **2. Hardwired AXI4 Constants** | `m_axi_awid[7:0]`, `m_axi_awsize[2:0]`, `m_axi_awburst[1:0]`, `m_axi_bid[7:0]` | **`21`** | `TIED_OFF_SIDEBAND_OR_CONST_ADDR` | **Waive** |
| **3. Burst & Length Parameter MSBs** | `m_axi_awlen{,_reg,_next}[7:4]` (`12`), `tr_word_count_{reg,next}[19:7]` (`26`) | **`38`** | `STATIC_PARAM_DEAD_CODE` | **Waive** |
| **4. Architectural Constants** | `rst` (`1`), `out_fifo_full` (`1`), `strb_offset_mask_{reg,next}[3]` (`2`: `4'b1111 << offset[1:0]` always sets `[3]=1`) | **`4`** | `STATIC_PARAM_DEAD_CODE` / `IMPOSSIBLE_BOOLEAN_COMBO` | **Waive** |
| **5. `LEN_WIDTH=20` 1 MB Ceiling MSBs** | `[19:9]` across `9` buses (`s_axis_write_desc_len`, `m_axis_write_desc_status_len{,_reg,_next}`, `op_word_count_{reg,next}`, `length_{reg,next}`, `status_fifo_wr_len`) | **`99`** | `STATIC_PARAM_DEAD_CODE` *(Scope Bound)* | **Waive** |
| **6. Error-Response Bits (`SLVERR`/`DECERR`)** | `m_axi_bresp[1:0]` (`2`), `bresp_{reg,next}[1:0]` (`4`), `m_axis_write_desc_status_error{,_reg,_next}[3:0]` (`12`) | **`18`** | `DEFERRED_FAULT_INJECTION` | **Keep Uncovered (TB Gap Note)** |
| **7. Static Config Pins** | `enable` (`1`), `abort` (`1`) | **`2`** | `TIED_OFF_SIDEBAND_OR_CONST_ADDR` | **Keep Visible** *(or waive static config)* |

- **Closed Actionable Toggle Items (`+64` Bits — `601 -> 665 / 966`):** `out_fifo_half_full_reg` & `m_axi_wready_int` (`+2`), `addr[15:13,4:2]` & `tag[7:2]` & `status_len*[8]` (`+48`), `status_fifo_*_ptr[5:3]` & `active_count_reg[5:2]` & `active_count_av_reg` (`+14`).
- **S2MM Toggle Totals:** `665 / 966 (68.84%)` Raw $\rightarrow$ **`665 / 784 (84.82%)`** ex-`182` pure dead/tied bits $\rightarrow$ **`665 / 685 (97.08%)`** ex-`281` dead + `1 MB` MSBs!

---

## 5. FSM Coverage & Top-Level `axi_dma` Summary (Verified in `pasted_imc_coverage_report.txt`)

- **FSM State & Transition Coverage:**
  - `axi_dma_rd_inst.axi_state_reg`: **`2 / 2` states (`100.0%`), `2 / 2` transitions (`100.0%`)**
  - `axi_dma_rd_inst.axis_state_reg`: **`2 / 2` states (`100.0%`), `2 / 2` transitions (`100.0%`)**
  - `axi_dma_wr_inst.state_reg`: **`5 / 5` states (`100.0%`), `8 / 8` transitions (`100.0%`)** (`STATE_IDLE`, `STATE_START`, `STATE_WRITE`, `STATE_FINISH_BURST`, `STATE_DROP_DATA`)
  - **Total FSM Coverage:** **`9 / 9` states (`100.0%`) & `12 / 12` transitions (`100.0%`)**
- **Top-Level `axi_dma` Local Port Toggle:** **`277 / 463 (59.83%)` Raw** $\rightarrow$ **`277 / 310 (89.35%)` Ex-Dead+1MB** (`68` disabled sidebands + `42` AXI constants + `8` burst MSBs + `2` `rst`/`tkeep[0]` + `33` `1 MB` MSBs = `153` waived; remaining `33` unwaived = `12` `SLVERR`/`DECERR` + `18` `0xA000` MM2S data prefix + `3` static `en`/`abort`).
