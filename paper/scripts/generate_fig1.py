#!/usr/bin/env python3
"""
Generate Fig. 1: Top-Level Full-Duplex AXI4 DMA Subsystem Microarchitecture
Publication-Grade IEEE Conference Layout:
- Completely decoupled, symmetrical dual-engine architecture:
  * Left: MM2S Read Engine (desc_rd_if + m_axis_if + AXI4 Read Master)
  * Right: S2MM Write Engine (desc_wr_if + s_axis_if + AXI4 Write Master)
  * Bottom: Shared AXI4 Interconnect & System Memory
- All signals 100% visible, no hidden/cramped plumbing lines
- No tiny unreadable signal lists (clean IEEE bus channel labels)
- Centered labels over external bus segments
- Zero collisions, generous padding, crystal clear typography
"""

import os
import matplotlib
import tempfile
os.environ['MPLCONFIGDIR'] = tempfile.gettempdir()
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

def create_figure1(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    # 9.2 x 5.6 inches - wide IEEE 2-column format
    fig, ax = plt.subplots(figsize=(9.2, 5.6), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    
    plt.rcParams['font.sans-serif'] = 'Arial'
    
    # Palette
    C_DUT_BG = '#F8FAFC'
    C_DUT_BORDER = '#1E293B'
    
    C_RD_BORDER = '#2563EB'   # Royal blue
    C_RD_BG = '#EFF6FF'       # Soft blue fill
    
    C_WR_BORDER = '#9333EA'   # Vibrant purple
    C_WR_BG = '#FAF5FF'       # Soft purple fill
    
    C_BLOCK_BG = '#FFFFFF'
    C_BLOCK_BORDER = '#94A3B8'
    C_TEXT = '#0F172A'
    C_TEXT_MUTED = '#475569'
    C_MEM_BG = '#F1F5F9'
    C_MEM_BORDER = '#334155'

    # =========================================================================
    # 1. OUTER CONTAINER: axi_dma.v
    # =========================================================================
    # x: [19.0, 81.0], y: [23.0, 96.0]
    dut_box = FancyBboxPatch(
        (19.0, 23.0), 62.0, 73.0,
        boxstyle="round,pad=0.3,rounding_size=1.2",
        facecolor=C_DUT_BG, edgecolor=C_DUT_BORDER,
        linewidth=1.8, linestyle='--'
    )
    ax.add_patch(dut_box)
    
    # DUT Title banner inside top of outer box
    ax.text(50.0, 93.2, "axi_dma.v  (Full-Duplex Top-Level DMA Subsystem Core)",
            ha='center', va='center', fontsize=10.2, fontweight='bold', color=C_TEXT)

    # =========================================================================
    # 2. LEFT ENGINE: axi_dma_rd.v (MM2S Datapath)
    # =========================================================================
    # x: [21.5, 48.5] (w=27.0), y: [26.0, 88.5] (h=62.5)
    rd_box = FancyBboxPatch(
        (21.5, 26.0), 27.0, 62.5,
        boxstyle="round,pad=0.25,rounding_size=1.0",
        facecolor=C_RD_BG, edgecolor=C_RD_BORDER,
        linewidth=1.5
    )
    ax.add_patch(rd_box)

    # Header with generous clearance
    ax.text(35.0, 84.5, "axi_dma_rd.v\n(MM2S Read Engine)",
            ha='center', va='center', fontsize=9.0, fontweight='bold', color='#1D4ED8', linespacing=1.1)

    # 5 Sub-blocks inside axi_dma_rd.v
    rd_blocks = [
        ("Read Command FSM\n(CMD_IDLE, ADDR, WAIT)", 75.0, 6.2),
        ("Read Data FSM\n(DATA_IDLE, BURST)", 65.5, 6.2),
        ("Dynamic Barrel Shifter\n(src_addr[1:0] Align)", 56.0, 6.2),
        ("4KB Page Boundary\nClamp Calculator", 46.5, 6.2),
        ("TKEEP & TLAST Mask\nFraming Generator", 36.0, 7.2)
    ]
    for label, y_center, h in rd_blocks:
        sub = FancyBboxPatch(
            (23.0, y_center - h/2), 24.0, h,
            boxstyle="round,pad=0.15,rounding_size=0.6",
            facecolor=C_BLOCK_BG, edgecolor=C_BLOCK_BORDER,
            linewidth=0.9
        )
        ax.add_patch(sub)
        ax.text(35.0, y_center, label, ha='center', va='center',
                fontsize=7.3, color=C_TEXT, linespacing=1.05)

    # =========================================================================
    # 3. RIGHT ENGINE: axi_dma_wr.v (S2MM Datapath)
    # =========================================================================
    # x: [51.5, 78.5] (w=27.0), y: [26.0, 88.5] (h=62.5)
    wr_box = FancyBboxPatch(
        (51.5, 26.0), 27.0, 62.5,
        boxstyle="round,pad=0.25,rounding_size=1.0",
        facecolor=C_WR_BG, edgecolor=C_WR_BORDER,
        linewidth=1.5
    )
    ax.add_patch(wr_box)

    # Header with generous clearance
    ax.text(65.0, 84.5, "axi_dma_wr.v\n(S2MM Write Engine)",
            ha='center', va='center', fontsize=9.0, fontweight='bold', color='#7E22CE', linespacing=1.1)

    # 5 Sub-blocks inside axi_dma_wr.v
    wr_blocks = [
        ("Write 5-State FSM\n(IDLE, ADDR, WR, RESP, DONE)", 75.0, 6.2),
        ("2-Cycle Skid Buffer FIFO\n(skid_reg0, skid_reg1)", 65.5, 6.2),
        ("Dynamic WSTRB Byte\nEnable Synthesizer", 56.0, 6.2),
        ("Unaligned Write\nBarrel Shifter", 46.5, 6.2),
        ("4KB Page Clamp &\nEarly TLAST Detector", 36.0, 7.2)
    ]
    for label, y_center, h in wr_blocks:
        sub = FancyBboxPatch(
            (53.0, y_center - h/2), 24.0, h,
            boxstyle="round,pad=0.15,rounding_size=0.6",
            facecolor=C_BLOCK_BG, edgecolor=C_BLOCK_BORDER,
            linewidth=0.9
        )
        ax.add_patch(sub)
        ax.text(65.0, y_center, label, ha='center', va='center',
                fontsize=7.3, color=C_TEXT, linespacing=1.05)

    # =========================================================================
    # 4. SHARED SYSTEM MEMORY INTERCONNECT (Bottom)
    # =========================================================================
    mem_box = FancyBboxPatch(
        (20.5, 2.5), 59.0, 10.5,
        boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor=C_MEM_BG, edgecolor=C_MEM_BORDER,
        linewidth=1.4
    )
    ax.add_patch(mem_box)
    ax.text(50.0, 7.75, "Shared AXI4 Interconnect & System Memory (SRAM / DDR)\nMulti-Port Crossbar with Concurrent Read/Write Access",
            ha='center', va='center', fontsize=8.4, fontweight='bold', color=C_TEXT, linespacing=1.15)

    def draw_arrow(x1, y1, x2, y2, color, style='->', lw=1.6):
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=10, lw=lw, color=color)
        ax.add_patch(arrow)

    # =========================================================================
    # 5. EXTERNAL INTERFACES (Clean Centered Labels, 100% Visibility)
    # =========================================================================

    # --- LEFT SIDE (MM2S Domain) ---
    # 1. desc_rd_if (MM2S Descriptor Command & Status)
    draw_arrow(1.5, 75.0, 21.5, 75.0, color='#1D4ED8', style='<->', lw=1.6)
    ax.text(10.5, 79.2, "desc_rd_if", ha='center', va='bottom',
            fontsize=8.2, fontweight='bold', color='#1D4ED8')
    ax.text(10.5, 72.0, "MM2S Cmd / Status\n(Descriptor Port)", ha='center', va='top',
            fontsize=6.8, color=C_TEXT_MUTED, linespacing=1.05)

    # 2. m_axis_if (MM2S Egress Stream Master)
    draw_arrow(21.5, 46.5, 1.5, 46.5, color='#0284C7', style='->', lw=1.6)
    ax.text(10.5, 50.7, "m_axis_if", ha='center', va='bottom',
            fontsize=8.2, fontweight='bold', color='#0284C7')
    ax.text(10.5, 43.5, "Egress Stream Master\n(AXI4-Stream 32-bit)", ha='center', va='top',
            fontsize=6.8, color=C_TEXT_MUTED, linespacing=1.05)

    # --- RIGHT SIDE (S2MM Domain) ---
    # 1. desc_wr_if (S2MM Descriptor Command & Status)
    draw_arrow(98.5, 75.0, 78.5, 75.0, color='#7E22CE', style='<->', lw=1.6)
    ax.text(89.5, 79.2, "desc_wr_if", ha='center', va='bottom',
            fontsize=8.2, fontweight='bold', color='#7E22CE')
    ax.text(89.5, 72.0, "S2MM Cmd / Status\n(Descriptor Port)", ha='center', va='top',
            fontsize=6.8, color=C_TEXT_MUTED, linespacing=1.05)

    # 2. s_axis_if (S2MM Ingress Stream Slave)
    draw_arrow(98.5, 46.5, 78.5, 46.5, color='#D97706', style='->', lw=1.6)
    ax.text(89.5, 50.7, "s_axis_if", ha='center', va='bottom',
            fontsize=8.2, fontweight='bold', color='#D97706')
    ax.text(89.5, 43.5, "Ingress Stream Slave\n(AXI4-Stream 32-bit)", ha='center', va='top',
            fontsize=6.8, color=C_TEXT_MUTED, linespacing=1.05)

    # --- BOTTOM (Memory Buses) ---
    # AXI4 Read Master Bus (AR & R)
    draw_arrow(35.0, 26.0, 35.0, 13.0, color='#1D4ED8', style='<->', lw=1.6)
    ax.text(35.0, 19.5, "AXI4 Read Master\n[AR & R Channels]",
            ha='center', va='center', fontsize=7.4, fontweight='bold', color='#1D4ED8',
            linespacing=1.1,
            bbox=dict(boxstyle='round,pad=0.35', facecolor='#EFF6FF', edgecolor='#93C5FD', lw=1.0))

    # AXI4 Write Master Bus (AW, W, B)
    draw_arrow(65.0, 26.0, 65.0, 13.0, color='#7E22CE', style='<->', lw=1.6)
    ax.text(65.0, 19.5, "AXI4 Write Master\n[AW, W, & B Channels]",
            ha='center', va='center', fontsize=7.4, fontweight='bold', color='#7E22CE',
            linespacing=1.1,
            bbox=dict(boxstyle='round,pad=0.35', facecolor='#FAF5FF', edgecolor='#D8B4FE', lw=1.0))

    # Save outputs
    png_path = os.path.join(output_dir, "fig1_dma_microarchitecture.png")
    pdf_path = os.path.join(output_dir, "fig1_dma_microarchitecture.pdf")
    
    plt.tight_layout()
    plt.savefig(png_path, dpi=300, bbox_inches='tight', pad_inches=0.06)
    plt.savefig(pdf_path, bbox_inches='tight', pad_inches=0.06)
    plt.close()
    
    print(f"[OK] Re-generated Fig. 1 PNG: {png_path}")
    print(f"[OK] Re-generated Fig. 1 PDF: {pdf_path}")

if __name__ == '__main__':
    out_dir = r"C:\Users\admin\OneDrive\Desktop\axi_vip_project\axi4_vip\paper\figures"
    create_figure1(out_dir)
