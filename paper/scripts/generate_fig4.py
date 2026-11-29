#!/usr/bin/env python3
"""
Generate Fig. 4: 5-Stage Autonomous Algorithmic Scoreboard Architecture & Defect Interception
Targeted for IEEE Conference Paper (IEEE VLSI TSA 2027)
"""

import os
import matplotlib
import tempfile
os.environ['MPLCONFIGDIR'] = tempfile.gettempdir()
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

def create_figure4(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    # 8.6 x 5.0 inches - wide IEEE landscape format with generous margins
    fig, ax = plt.subplots(figsize=(8.6, 5.0), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    
    plt.rcParams['font.sans-serif'] = 'Arial'

    # Title Banner
    ax.text(50, 96, "5-Stage Autonomous Algorithmic Scoreboard Architecture & Defect Interception",
            ha='center', va='center', fontsize=10.5, fontweight='bold', color='#0F172A')

    # Color themes for the 5 stages
    stages = [
        {
            "num": "STAGE 1",
            "name": "Descriptor Dispatch &\nIn-Flight Tracking",
            "bg": "#EFF6FF", "border": "#2563EB", "tc": "#1D4ED8",
            "x": 1.5, "w": 17.5,
            "items": [
                "TLM Ingestion:\ndesc_rd / desc_wr",
                "Assign transfer_id\n& In-Flight Entry",
                "Tag Table Registration:\npending_tag_table[tag]",
                "Check Tag Isolation\n& Address Bounds"
            ]
        },
        {
            "num": "STAGE 2",
            "name": "Algorithmic Reference\nDatapath Predictor",
            "bg": "#F0FDF4", "border": "#16A34A", "tc": "#15803D",
            "x": 20.5, "w": 19.5,
            "items": [
                "Unaligned Shift Model:\nsrc_addr[1:0] Barrel Shift",
                "Dynamic WSTRB Model:\nWSTRB0, WSTRBi, WSTRB_tail",
                "4KB Clamp Predictor:\nDetect boundary splits",
                "Stream TKEEP / TLAST\nPayload Framing Model"
            ]
        },
        {
            "num": "STAGE 3",
            "name": "Deep Expected\nTransaction Queues",
            "bg": "#FFFBEB", "border": "#D97706", "tc": "#B45309",
            "x": 41.5, "w": 17.5,
            "items": [
                "exp_axis_queue[$]\nGolden Stream Beats",
                "exp_mem_queue[$]\nGolden Memory Bytes",
                "exp_status_queue[$]\nExpected Tags & Lens",
                "FIFO Invariant:\nZero dropped beats"
            ]
        },
        {
            "num": "STAGE 4",
            "name": "In-Flight Handshake\nCheckers (14 Checkers)",
            "bg": "#FAF5FF", "border": "#9333EA", "tc": "#7E22CE",
            "x": 60.5, "w": 19.5,
            "items": [
                "check_rd_data()\nBeat-by-beat stream match",
                "check_wr_data()\nMemory commit vs WSTRB",
                "check_tlast_position()\nFraming & early TLAST",
                "check_rd_status()\n[Intercepted Defect D1!]"
            ]
        },
        {
            "num": "STAGE 5",
            "name": "Zero-Leak Phase\nAuditor & Sign-Off",
            "bg": "#FEF2F2", "border": "#DC2626", "tc": "#B91C1C",
            "x": 81.5, "w": 17.0,
            "items": [
                "check_phase() Audit",
                "exp_axis_queue.size()\n== 0",
                "exp_mem_queue.size()\n== 0",
                "All Tags Retired\nZero Stranded Bytes"
            ]
        }
    ]

    for stg in stages:
        # Container
        box = FancyBboxPatch(
            (stg["x"], 16), stg["w"], 75,
            boxstyle="round,pad=0.25,rounding_size=1.0",
            facecolor=stg["bg"], edgecolor=stg["border"],
            linewidth=1.4
        )
        ax.add_patch(box)
        
        # Stage Header
        ax.text(stg["x"] + stg["w"]/2, 87.5, stg["num"],
                ha='center', va='center', fontsize=7.2, fontweight='bold', color=stg["tc"])
        ax.text(stg["x"] + stg["w"]/2, 81.5, stg["name"],
                ha='center', va='center', fontsize=7.4, fontweight='bold', color='#0F172A', linespacing=1.05)

        # Items
        y_coords = [68, 54, 40, 26]
        for idx, itm in enumerate(stg["items"]):
            yc = y_coords[idx]
            ibox = FancyBboxPatch(
                (stg["x"] + 1.0, yc - 5.5), stg["w"] - 2.0, 11,
                boxstyle="round,pad=0.15,rounding_size=0.5",
                facecolor='#FFFFFF', edgecolor='#CBD5E1', lw=0.9
            )
            ax.add_patch(ibox)
            
            # Special highlight for Defect D1 callout
            if "Defect D1" in itm:
                ibox.set_edgecolor('#DC2626')
                ibox.set_linewidth(1.3)
                ibox.set_facecolor('#FEF2F2')
                ax.text(stg["x"] + stg["w"]/2, yc, itm, ha='center', va='center',
                        fontsize=6.1, fontweight='bold', color='#DC2626', linespacing=1.05)
            else:
                ax.text(stg["x"] + stg["w"]/2, yc, itm, ha='center', va='center',
                        fontsize=6.0, color='#334155', linespacing=1.05)

    # Inter-stage arrows
    arrow_xs = [(19.0, 20.5), (40.0, 41.5), (59.0, 60.5), (80.0, 81.5)]
    for x1, x2 in arrow_xs:
        ax.add_patch(FancyArrowPatch((x1, 55), (x2, 55), arrowstyle='->', mutation_scale=9, lw=1.3, color='#475569'))

    # Bottom Callout for Defect D1 Interception
    callout_box = FancyBboxPatch(
        (4, 1.5), 92, 11.5,
        boxstyle="round,pad=0.25,rounding_size=0.8",
        facecolor='#FFF1F2', edgecolor='#F43F5E',
        linewidth=1.2
    )
    ax.add_patch(callout_box)
    ax.text(50, 9.5, "Silicon Defect D1 Interception Mechanism (Stage 4 check_rd_status)",
            ha='center', va='center', fontsize=8.0, fontweight='bold', color='#9F1239')
    ax.text(50, 4.8, "Flagged FATAL protocol violation when baseline RTL asserted s_valid on memory RLAST\nwhile exp_axis_queue still held 8 pending beats under downstream stream backpressure.",
            ha='center', va='center', fontsize=6.6, color='#881337', linespacing=1.15)

    png_path = os.path.join(output_dir, "fig4_scoreboard_architecture.png")
    pdf_path = os.path.join(output_dir, "fig4_scoreboard_architecture.pdf")
    
    plt.tight_layout()
    plt.savefig(png_path, dpi=300, bbox_inches='tight', pad_inches=0.08)
    plt.savefig(pdf_path, bbox_inches='tight', pad_inches=0.08)
    plt.close()
    
    print(f"[OK] Generated Fig. 4 PNG: {png_path}")
    print(f"[OK] Generated Fig. 4 PDF: {pdf_path}")

if __name__ == '__main__':
    out_dir = r"C:\Users\admin\OneDrive\Desktop\axi_vip_project\axi4_vip\paper\figures"
    create_figure4(out_dir)
