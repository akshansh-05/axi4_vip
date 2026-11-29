#!/usr/bin/env python3
"""
Generate Fig. 2: Reusable Multi-VIP Architecture (AXI-MM, AXI-Stream, DMA Descriptor VIPs)
Targeted for IEEE Conference Paper (IEEE VLSI TSA 2027)
"""

import os
import matplotlib
import tempfile
os.environ['MPLCONFIGDIR'] = tempfile.gettempdir()
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

def create_figure2(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    # 7.4 x 4.2 inches
    fig, ax = plt.subplots(figsize=(7.4, 4.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    
    plt.rcParams['font.sans-serif'] = 'Arial'
    
    # Outer dashed container: Reusable VIP Suite
    suite_box = FancyBboxPatch(
        (2, 6), 96, 88,
        boxstyle="round,pad=0.5,rounding_size=1.5",
        facecolor='#F8FAFC', edgecolor='#334155',
        linewidth=1.6, linestyle='--'
    )
    ax.add_patch(suite_box)
    ax.text(50, 90.5, "Modular IEEE 1800.2-Compliant Reusable Verification IP (VIP) Suite",
            ha='center', va='center', fontsize=10.5, fontweight='bold', color='#0F172A')

    # Color definitions for 3 VIPs
    vips = [
        {
            "name": "1. axi_mm_vip (AXI-MM)",
            "subtitle": "AXI4 Memory-Mapped Master / Slave VIP",
            "x": 4.5, "w": 28.5,
            "bg": "#EFF6FF", "border": "#2563EB", "sub_bg": "#FFFFFF",
            "components": [
                ("axi_mm_sequencer", "Burst & Latency Item Sequences"),
                ("axi_mm_driver", "Reactive AR/R & AW/W/B Handshaker\nSlave Memory Responder Model"),
                ("axi_mm_monitor", "Full Protocol Checking, RLAST/WLAST\nAddress Wrap & 4KB Clamp Assertions"),
                ("axi_mm_agent_config", "is_active, is_slave, slave_delay_min/max")
            ],
            "vif": "Virtual Interface: axi_mm_if\n(32b Data, 16b Addr, 8b ID, AR/R/AW/W/B)",
            "out_label": "analysis_port (ap_axi)"
        },
        {
            "name": "2. axis_vip (AXI-Stream)",
            "subtitle": "AXI4-Stream Producer / Consumer VIP",
            "x": 35.5, "w": 28.5,
            "bg": "#F0FDF4", "border": "#16A34A", "sub_bg": "#FFFFFF",
            "components": [
                ("axis_sequencer", "Byte Stream Frame Sequences"),
                ("axis_driver", "Producer/Consumer Modes, TKEEP Masking\nTLAST Egress & Backpressure Throttle"),
                ("axis_monitor", "Cycle-Accurate Stream Packet Monitor\nInter-Beat Delay & Bubble Auditor"),
                ("axis_agent_config", "is_tx_producer, is_rx_consumer\nrandom_tready_jitter (0-5 cycles)")
            ],
            "vif": "Virtual Interface: axis_if\n(32b TDATA, 4b TKEEP, 1b TLAST, TVALID/READY)",
            "out_label": "analysis_port (ap_axis)"
        },
        {
            "name": "3. dma_desc_vip (Descriptor)",
            "subtitle": "DMA Command & Status Channel VIP",
            "x": 66.5, "w": 28.5,
            "bg": "#FAF5FF", "border": "#7E22CE", "sub_bg": "#FFFFFF",
            "components": [
                ("dma_desc_sequencer", "Descriptor Item Sequences"),
                ("dma_desc_driver", "Dual-Port: Command Driving (valid/ready)\nStatus Retirement Handshake Tracker"),
                ("dma_desc_monitor", "Descriptor In-Flight Lifetime Profiler\nPending Tag Table & Status Auditor"),
                ("dma_desc_agent_config", "is_active, max_in_flight_tags (1-16)\naddress_range_clamp, tag_randomizer")
            ],
            "vif": "Virtual Interface: dma_desc_if\n(16b Addr, 20b Length, 8b Tag, s_valid/s_tag)",
            "out_label": "analysis_port (ap_desc)"
        }
    ]

    for vip in vips:
        # VIP Main Container
        box = FancyBboxPatch(
            (vip["x"], 16), vip["w"], 71,
            boxstyle="round,pad=0.3,rounding_size=1.2",
            facecolor=vip["bg"], edgecolor=vip["border"],
            linewidth=1.4
        )
        ax.add_patch(box)
        
        # Header
        ax.text(vip["x"] + vip["w"]/2, 83.5, vip["name"],
                ha='center', va='center', fontsize=9.5, fontweight='bold', color=vip["border"])
        ax.text(vip["x"] + vip["w"]/2, 79.5, vip["subtitle"],
                ha='center', va='center', fontsize=6.8, color='#475569')

        # Components
        y_pos = [70, 58, 44, 32]
        heights = [8.5, 11, 12, 7.5]
        for idx, (cname, cdesc) in enumerate(vip["components"]):
            yp = y_pos[idx]
            h = heights[idx]
            cbox = FancyBboxPatch(
                (vip["x"] + 1.2, yp - h/2), vip["w"] - 2.4, h,
                boxstyle="round,pad=0.2,rounding_size=0.6",
                facecolor=vip["sub_bg"], edgecolor='#94A3B8',
                linewidth=0.9
            )
            ax.add_patch(cbox)
            ax.text(vip["x"] + vip["w"]/2, yp + h*0.22, cname,
                    ha='center', va='center', fontsize=7.2, fontweight='bold', color='#1E293B')
            ax.text(vip["x"] + vip["w"]/2, yp - h*0.22, cdesc,
                    ha='center', va='center', fontsize=6.0, color='#64748B', linespacing=1.1)

        # Virtual Interface Box
        vbox = FancyBboxPatch(
            (vip["x"] + 1.2, 17.5), vip["w"] - 2.4, 7.0,
            boxstyle="round,pad=0.2,rounding_size=0.6",
            facecolor='#FFFFFF', edgecolor=vip["border"],
            linewidth=1.0, linestyle=':'
        )
        ax.add_patch(vbox)
        ax.text(vip["x"] + vip["w"]/2, 21.0, vip["vif"],
                ha='center', va='center', fontsize=6.1, fontweight='semibold', color=vip["border"])

        # Analysis Port circle and exit arrow
        ax.plot([vip["x"] + vip["w"]/2], [11.5], marker='o', markersize=6.5,
                color=vip["border"], fillstyle='full')
        ax.text(vip["x"] + vip["w"]/2, 11.5, "ap", ha='center', va='center',
                fontsize=5.2, fontweight='bold', color='#FFFFFF')
        
        arrow = FancyArrowPatch(
            (vip["x"] + vip["w"]/2, 11.5), (vip["x"] + vip["w"]/2, 3),
            arrowstyle='->', mutation_scale=9, linewidth=1.2, color=vip["border"]
        )
        ax.add_patch(arrow)
        ax.text(vip["x"] + vip["w"]/2, 1.2, "To Subsystem Scoreboard\n& Functional Coverage",
                ha='center', va='top', fontsize=5.8, fontweight='semibold', color='#334155')

    png_path = os.path.join(output_dir, "fig2_vip_architecture.png")
    pdf_path = os.path.join(output_dir, "fig2_vip_architecture.pdf")
    
    plt.tight_layout()
    plt.savefig(png_path, dpi=300, bbox_inches='tight', pad_inches=0.08)
    plt.savefig(pdf_path, bbox_inches='tight', pad_inches=0.08)
    plt.close()
    
    print(f"[OK] Generated Fig. 2 PNG: {png_path}")
    print(f"[OK] Generated Fig. 2 PDF: {pdf_path}")

if __name__ == '__main__':
    out_dir = r"C:\Users\admin\OneDrive\Desktop\axi_vip_project\axi4_vip\paper\figures"
    create_figure2(out_dir)
