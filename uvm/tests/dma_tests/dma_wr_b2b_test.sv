// File: dma_wr_b2b_test.sv
// Description: Feature Test for S2MM_02: Back-to-Back (B2B) Pipelined Descriptor Writes.
//              Verifies that the DMA write engine accepts back-to-back descriptors
//              without bubbles, manages status tracking FIFO credits correctly, and
//              successfully streams and writes both packets without data corruption.

`ifndef DMA_WR_B2B_TEST_SV
`define DMA_WR_B2B_TEST_SV

class dma_wr_b2b_test extends dma_base_test;

    typedef dma_wr_desc_b2b_seq        #(ADDR_WIDTH, LEN_WIDTH, TAG_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) wr_desc_b2b_seq_type;
    typedef dma_wr_desc_nominal_seq    #(ADDR_WIDTH, LEN_WIDTH, TAG_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) nom_desc_seq_type;
    typedef dma_wr_desc_multiburst_seq #(ADDR_WIDTH, LEN_WIDTH, TAG_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) mb_desc_seq_type;
    typedef axis_packet_seq            #(DATA_WIDTH, STRB_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH)            axis_pkt_seq_type;

    `uvm_component_utils(dma_wr_b2b_test)

    function new(string name = "dma_wr_b2b_test", uvm_component parent = null);
        super.new(name, parent);
    endfunction : new

    virtual task run_phase(uvm_phase phase);
        wr_desc_b2b_seq_type wr_b2b_seq;
        nom_desc_seq_type    nom_desc_seq;
        mb_desc_seq_type     mb_desc_seq;
        axis_pkt_seq_type    axis_pkt_seq;

        phase.raise_objection(this, "Starting S2MM_02 Back-to-Back Write Test");

        `uvm_info(get_type_name(), "Starting S2MM_02 Back-to-Back Pipelined Descriptor Write Test (2 x 64B)", UVM_LOW)

        wr_b2b_seq = wr_desc_b2b_seq_type::type_id::create("wr_b2b_seq");
        wr_b2b_seq.dest_addr1  = 16'h2000;
        wr_b2b_seq.buffer_len1 = 64;
        wr_b2b_seq.xfer_tag1   = 8'h01;

        wr_b2b_seq.dest_addr2       = 16'h3000;
        wr_b2b_seq.buffer_len2      = 64;
        wr_b2b_seq.xfer_tag2        = 8'h02;
        wr_b2b_seq.inter_desc_delay = 0; // Wire-speed back-to-back descriptor issuance (0-cycle bubble)

        axis_pkt_seq = axis_pkt_seq_type::type_id::create("axis_pkt_seq");
        axis_pkt_seq.num_packets          = 2;
        axis_pkt_seq.min_beats            = 16;
        axis_pkt_seq.max_beats            = 16;
        axis_pkt_seq.force_full_last_keep = 1'b1; // Exactly 64 bytes per packet
        axis_pkt_seq.inter_packet_delay   = 0;    // Wire-speed streaming across packet boundaries (0-cycle gap)
        axis_pkt_seq.inter_beat_delay     = 0;    // Seamless streaming between beats (0-cycle gap)

        fork
            begin
                wr_b2b_seq.start(env.dma_wr_desc_agent.seqr);
            end
            begin
                axis_pkt_seq.start(env.axis_wr_agent.seqr);
            end
        join

        #500;
        `uvm_info(get_type_name(), "S2MM_02 Back-to-Back Write transfers completed", UVM_LOW)

        // Phase 2: 32-Burst Status FIFO & Credit Counter Saturation
        // Holds BVALID for 130 cycles while queuing 31 x 4B bursts + 1 x 256B (4-burst) write:
        // Burst 32 saturates active_count_reg=32 (Expr #17.1.4) and drops active_count_av_reg=0,
        // stalling Burst 2 of the 256B write inside STATE_START (Expr #8.1.2).
        `uvm_info(get_type_name(), "Phase 2: 32-Burst Status FIFO Saturation Stress (31 x 4B + 1 x 256B)", UVM_LOW)
        cfg_wr.bvalid_delay = 130;

        fork
            begin
                for (int i = 0; i < 31; i++) begin
                    nom_desc_seq = nom_desc_seq_type::type_id::create($sformatf("nom_p2_%0d", i));
                    nom_desc_seq.dest_addr  = 16'h4000 + (i * 16'h0040);
                    nom_desc_seq.buffer_len = 4;
                    nom_desc_seq.xfer_tag   = 8'h20 + i;
                    nom_desc_seq.start(env.dma_wr_desc_agent.seqr);
                end
                mb_desc_seq = mb_desc_seq_type::type_id::create("mb_p2");
                mb_desc_seq.dest_addr  = 16'h5000;
                mb_desc_seq.buffer_len = 256;
                mb_desc_seq.xfer_tag   = 8'h3F;
                mb_desc_seq.start(env.dma_wr_desc_agent.seqr);
            end
            begin
                axis_pkt_seq = axis_pkt_seq_type::type_id::create("axis_p2_short");
                axis_pkt_seq.num_packets          = 31;
                axis_pkt_seq.min_beats            = 1;
                axis_pkt_seq.max_beats            = 1;
                axis_pkt_seq.force_full_last_keep = 1'b1;
                axis_pkt_seq.inter_packet_delay   = 0;
                axis_pkt_seq.inter_beat_delay     = 0;
                axis_pkt_seq.start(env.axis_wr_agent.seqr);

                axis_pkt_seq = axis_pkt_seq_type::type_id::create("axis_p2_mb");
                axis_pkt_seq.num_packets          = 1;
                axis_pkt_seq.min_beats            = 64;
                axis_pkt_seq.max_beats            = 64;
                axis_pkt_seq.force_full_last_keep = 1'b1;
                axis_pkt_seq.inter_packet_delay   = 0;
                axis_pkt_seq.inter_beat_delay     = 0;
                axis_pkt_seq.start(env.axis_wr_agent.seqr);
            end
            begin
                #1600;
                cfg_wr.bvalid_delay = 2; // Release remaining queued B responses rapidly after saturation
            end
        join
        #3500;

        // Phase 3: Simultaneous inc_active && dec_active Collision + Status FIFO [5:0] Full Wrap
        // 28 rapid 4B bursts (every 3 clocks) vs bvalid_delay=2 (every 4 clocks) forces
        // inc_active && dec_active collision (Expr #18.1.3) and pushes cumulative burst ptr past 64.
        `uvm_info(get_type_name(), "Phase 3: Simultaneous Push/Pop & Status FIFO Pointer Wrap (28 x 4B)", UVM_LOW)
        cfg_wr.bvalid_delay = 2;

        fork
            begin
                for (int i = 0; i < 28; i++) begin
                    nom_desc_seq = nom_desc_seq_type::type_id::create($sformatf("nom_p3_%0d", i));
                    nom_desc_seq.dest_addr  = 16'h6000 + (i * 16'h0040);
                    nom_desc_seq.buffer_len = 4;
                    nom_desc_seq.xfer_tag   = 8'h40 + i;
                    nom_desc_seq.start(env.dma_wr_desc_agent.seqr);
                end
            end
            begin
                axis_pkt_seq = axis_pkt_seq_type::type_id::create("axis_p3_short");
                axis_pkt_seq.num_packets          = 28;
                axis_pkt_seq.min_beats            = 1;
                axis_pkt_seq.max_beats            = 1;
                axis_pkt_seq.force_full_last_keep = 1'b1;
                axis_pkt_seq.inter_packet_delay   = 0;
                axis_pkt_seq.inter_beat_delay     = 0;
                axis_pkt_seq.start(env.axis_wr_agent.seqr);
            end
        join
        #1500;

        cfg_wr.bvalid_delay = 0;

        #500;
        phase.drop_objection(this, "Completed S2MM_02 Back-to-Back Write Test");
    endtask : run_phase

endclass : dma_wr_b2b_test

`endif // DMA_WR_B2B_TEST_SV
