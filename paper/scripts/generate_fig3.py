#!/usr/bin/env python3
"""
Generate Fig. 3: Integrated 6-Agent UVM Subsystem Verification Topology (dma_subsystem_env)
Targeted for IEEE Conference Paper (IEEE VLSI TSA 2027)
"""

import os
import matplotlib
import tempfile
os.environ['MPLCONFIGDIR'] = tempfile.gettempdir()
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

def create_figure3(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    # 7.4 x 4.8 inches - full 2-column wide layout
    fig, ax = plt.subplots(figsize=(7.4, 4.8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    
    plt.rcParams['font.sans-serif'] = 'Arial'

    # 1. Top Bar: Virtual Sequencer
    vseq_box = FancyBboxPatch(
        (15, 90.5), 70, 7.5,
        boxstyle="round,pad=0.2,rounding_size=1.0",
        facecolor='#F1F5F9', edgecolor='#0F172A',
        linewidth=1.4
    )
    ax.add_patch(vseq_box)
    ax.text(50, 94.2, "dma_virtual_sequencer & Coordinated Multi-Engine Virtual Sequences",
            ha='center', va='center', fontsize=8.5, fontweight='bold', color='#0F172A')

    # 2. Main Subsystem Environment Boundary
    env_box = FancyBboxPatch(
        (2, 22), 96, 66,
        boxstyle="round,pad=0.4,rounding_size=1.5",
        facecolor='#F8FAFC', edgecolor='#334155',
        linewidth=1.6, linestyle='--'
    )
    ax.add_patch(env_box)
    ax.text(50, 85.5, "dma_subsystem_env (Integrated UVM 1800.2 Verification Environment)",
            ha='center', va='center', fontsize=9.5, fontweight='bold', color='#1E293B')

    # 3. Center: DUT (axi_dma.v)
    dut_box = FancyBboxPatch(
        (38, 41), 24, 38,
        boxstyle="round,pad=0.3,rounding_size=1.2",
        facecolor='#FEF3C7', edgecolor='#D97706',
        linewidth=1.6
    )
    ax.add_patch(dut_box)
    ax.text(50, 74.5, "DUT: axi_dma.v\n(Full-Duplex DMA)",
            ha='center', va='center', fontsize=8.8, fontweight='bold', color='#92400E')
    
    # Internal DUT cores
    rd_core = FancyBboxPatch((40, 56.5), 20, 13.5, boxstyle="round,pad=0.15", facecolor='#EFF6FF', edgecolor='#3B82F6', lw=1.0)
    ax.add_patch(rd_core)
    ax.text(50, 63.2, "axi_dma_rd\n(MM2S Engine)", ha='center', va='center', fontsize=7.0, fontweight='bold', color='#1D4ED8')

    wr_core = FancyBboxPatch((40, 43.5), 20, 11.5, boxstyle="round,pad=0.15", facecolor='#FAF5FF', edgecolor='#A855F7', lw=1.0)
    ax.add_patch(wr_core)
    ax.text(50, 49.2, "axi_dma_wr\n(S2MM Engine)", ha='center', va='center', fontsize=7.0, fontweight='bold', color='#7E22CE')

    # Helper function for agent box
    def draw_agent(x, y, w, h, name, desc, bg, border, tc):
        b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8",
                           facecolor=bg, edgecolor=border, lw=1.2)
        ax.add_patch(b)
        ax.text(x + w/2, y + h*0.68, name, ha='center', va='center', fontsize=7.2, fontweight='bold', color=tc)
        ax.text(x + w/2, y + h*0.30, desc, ha='center', va='center', fontsize=5.8, color='#475569', linespacing=1.05)

    # 4. The 6 Agents around the DUT
    # Left Agents (Descriptors)
    draw_agent(5, 63, 26, 17, "desc_rd_agent (MM2S)", "Active Sequencer / Driver\nPassive Monitor (Cmd & Status)", "#EFF6FF", "#2563EB", "#1D4ED8")
    draw_agent(5, 42, 26, 17, "desc_wr_agent (S2MM)", "Active Sequencer / Driver\nPassive Monitor (Cmd & Status)", "#FAF5FF", "#9333EA", "#7E22CE")

    # Right Agents (AXI-Stream)
    draw_agent(69, 63, 26, 17, "axis_rd_agent (MM2S Sink)", "Passive/Active Stream Consumer\nRandomized TREADY Backpressure", "#F0FDF4", "#16A34A", "#15803D")
    draw_agent(69, 42, 26, 17, "axis_wr_agent (S2MM Src)", "Active Stream Producer Driver\nTKEEP / TLAST Stream Framing", "#FFFBEB", "#D97706", "#B45309")

    # Bottom Agents (AXI Memory & RAM)
    draw_agent(18, 25, 30, 13.5, "axi_mm_agent (AXI-MM)", "Reactive Slave / Bus Monitor\nAR/R & AW/W/B Protocol Checking", "#F1F5F9", "#475569", "#1E293B")
    draw_agent(52, 25, 30, 13.5, "ram_agent / Memory Subsystem", "Golden 64KB Dual-Port RAM Model\nEnd-to-End Loopback Storage", "#F8FAFC", "#64748B", "#334155")

    # Arrows from Agents to DUT
    def conn_arrow(x1, y1, x2, y2, style='<->', color='#334155', lw=1.1):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=8, lw=lw, color=color))

    conn_arrow(31, 71.5, 38, 64, style='<->', color='#2563EB', lw=1.3)
    conn_arrow(31, 50.5, 38, 49, style='<->', color='#9333EA', lw=1.3)
    conn_arrow(62, 64, 69, 71.5, style='->', color='#16A34A', lw=1.3)
    conn_arrow(69, 50.5, 62, 49, style='->', color='#D97706', lw=1.3)
    conn_arrow(33, 38.5, 45, 41, style='<->', color='#475569', lw=1.3)
    conn_arrow(50, 38.5, 55, 41, style='<->', color='#64748B', lw=1.3)

    # Sequencer distribution arrows from Top Bar
    ax.add_patch(FancyArrowPatch((20, 90.5), (18, 80), arrowstyle='->', mutation_scale=7, lw=1.0, color='#64748B', linestyle=':'))
    ax.add_patch(FancyArrowPatch((35, 90.5), (18, 59), arrowstyle='->', mutation_scale=7, lw=1.0, color='#64748B', linestyle=':'))
    ax.add_patch(FancyArrowPatch((65, 90.5), (82, 80), arrowstyle='->', mutation_scale=7, lw=1.0, color='#64748B', linestyle=':'))
    ax.add_patch(FancyArrowPatch((80, 90.5), (82, 59), arrowstyle='->', mutation_scale=7, lw=1.0, color='#64748B', linestyle=':'))

    # 5. Bottom Analysis Layer: Scoreboard & Functional Coverage
    scb_box = FancyBboxPatch(
        (5, 3), 43, 15,
        boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor='#EEF2FF', edgecolor='#4338CA',
        linewidth=1.4
    )
    ax.add_patch(scb_box)
    ax.text(26.5, 14, "5-Stage Autonomous Algorithmic Scoreboard",
            ha='center', va='center', fontsize=7.8, fontweight='bold', color='#3730A3')
    ax.text(26.5, 7.5, "Reference Predictors | Deep Queues (exp_axis, exp_mem)\n14 Real-Time Checkers | Status Retirement Drain Barriers",
            ha='center', va='center', fontsize=6.0, color='#475569', linespacing=1.1)

    cov_box = FancyBboxPatch(
        (52, 3), 43, 15,
        boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor='#ECFDF5', edgecolor='#059669',
        linewidth=1.4
    )
    ax.add_patch(cov_box)
    ax.text(73.5, 14, "Hierarchical Coverage Model (Cadence IMC)",
            ha='center', va='center', fontsize=7.8, fontweight='bold', color='#065F46')
    ax.text(73.5, 7.5, "12 Functional Covergroups: Descriptors, Streams, AXI Channels\nOrthogonal Concurrency Cross-Coverage & Toggle Metrics",
            ha='center', va='center', fontsize=6.0, color='#475569', linespacing=1.1)

    # Broad analysis lines from agents to scoreboard / coverage
    ax.text(50, 20.2, "TLM Analysis Ports (ap) Broadcast Transactions to Scoreboard & Coverage",
            ha='center', va='center', fontsize=6.2, fontweight='bold', color='#4338CA',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#FFFFFF', edgecolor='#A5B4FC', lw=0.8))

    png_path = os.path.join(output_dir, "fig3_uvm_env_topology.png")
    pdf_path = os.path.join(output_dir, "fig3_uvm_env_topology.pdf")
    
    plt.tight_layout()
    plt.savefig(png_path, dpi=300, bbox_inches='tight', pad_inches=0.08)
    plt.savefig(pdf_path, bbox_inches='tight', pad_inches=0.08)
    plt.close()
    
    print(f"[OK] Generated Fig. 3 PNG: {png_path}")
    print(f"[OK] Generated Fig. 3 PDF: {pdf_path}")

if __name__ == '__main__':
    out_dir = r"C:\Users\admin\OneDrive\Desktop\axi_vip_project\axi4_vip\paper\figures"
    create_figure3(out_dir)
