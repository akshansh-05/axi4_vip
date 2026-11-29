// File: dma_wr_multiburst_test.sv
// Description: Feature Test for S2MM_03: Multi-Burst Slicing Write (>16 Beats).
//              Verifies that write packets larger than AXI_MAX_BURST_LEN (64 bytes)
//              are automatically partitioned into consecutive 16-beat AXI bursts
//              (AWLEN=15) with correctly incrementing AWADDR, followed by short
//              4-byte (1-beat) writes to close single-beat completion and
//              addr/tag/status_len toggle coverage.

`ifndef DMA_WR_MULTIBURST_TEST_SV
`define DMA_WR_MULTIBURST_TEST_SV

class dma_wr_multiburst_test extends dma_base_test;

    typedef dma_wr_desc_multiburst_seq #(ADDR_WIDTH, LEN_WIDTH, TAG_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) wr_desc_seq_type;
    typedef dma_wr_desc_nominal_seq    #(ADDR_WIDTH, LEN_WIDTH, TAG_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) nom_desc_seq_type;
    typedef axis_packet_seq            #(DATA_WIDTH, STRB_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH)            axis_pkt_seq_type;

    `uvm_component_utils(dma_wr_multiburst_test)

    function new(string name = "dma_wr_multiburst_test", uvm_component parent = null);
        super.new(name, parent);
    endfunction : new

    // Helper task to issue a single-beat (4B, AWLEN=0) follow-up write
    task automatic run_short_wr(
        string       iter_name,
        bit [15:0]   addr,
        bit [7:0]    tag,
        int unsigned settle_delay
    );
        nom_desc_seq_type nom_desc_seq;
        axis_pkt_seq_type axis_pkt_seq;

        nom_desc_seq = nom_desc_seq_type::type_id::create($sformatf("nom_desc_%s", iter_name));
        nom_desc_seq.dest_addr  = addr;
        nom_desc_seq.buffer_len = 4;
        nom_desc_seq.xfer_tag   = tag;

        axis_pkt_seq = axis_pkt_seq_type::type_id::create($sformatf("axis_pkt_%s", iter_name));
        axis_pkt_seq.num_packets              = 1;
        axis_pkt_seq.min_beats                = 1;
        axis_pkt_seq.max_beats                = 1;
        axis_pkt_seq.forced_last_keep         = 4'b1111;
        axis_pkt_seq.force_full_last_keep     = 1'b1;
        axis_pkt_seq.inter_packet_delay       = 0;
        axis_pkt_seq.inter_beat_delay         = 0;
        axis_pkt_seq.initial_delay            = 0;
        axis_pkt_seq.enable_random_beat_delay = 0;
        axis_pkt_seq.max_delay                = 0;

        fork
            nom_desc_seq.start(env.dma_wr_desc_agent.seqr);
            axis_pkt_seq.start(env.axis_wr_agent.seqr);
        join
        #(settle_delay);
    endtask : run_short_wr

    virtual task run_phase(uvm_phase phase);
        wr_desc_seq_type  wr_desc_seq;
        axis_pkt_seq_type axis_pkt_seq;

        phase.raise_objection(this, "Starting S2MM_03 Multi-Burst Write Test");

        // Phase 1: Original S2MM_03 256B multi-burst write (4 x 16-beat bursts)
        `uvm_info(get_type_name(), "Starting S2MM_03 Multi-Burst Write Test (256 Bytes / 64 Beats -> 4 Bursts)", UVM_LOW)

        wr_desc_seq = wr_desc_seq_type::type_id::create("wr_desc_seq");
        wr_desc_seq.dest_addr  = 16'h2000;
        wr_desc_seq.buffer_len = 256;
        wr_desc_seq.xfer_tag   = 8'h03;

        axis_pkt_seq = axis_pkt_seq_type::type_id::create("axis_pkt_seq");
        axis_pkt_seq.num_packets          = 1;
        axis_pkt_seq.min_beats            = 64;   // 64 beats x 4 bytes = 256 bytes
        axis_pkt_seq.max_beats            = 64;
        axis_pkt_seq.force_full_last_keep = 1'b1; // Guarantee 4'b1111 on final beat
        axis_pkt_seq.inter_packet_delay   = 0;    // Wire-speed streaming across packets
        axis_pkt_seq.inter_beat_delay     = 0;    // Wire-speed continuous streaming across all 64 beats

        fork
            begin
                wr_desc_seq.start(env.dma_wr_desc_agent.seqr);
            end
            begin
                axis_pkt_seq.start(env.axis_wr_agent.seqr);
            end
        join

        #800;
        `uvm_info(get_type_name(), "S2MM_03 Multi-Burst Write transfer completed", UVM_LOW)

        // Phase 2: Short 4B (1-beat, AWLEN=0) follow-up writes
        // Drives 0x801C (tag 0xFF) -> 0x6004 (tag 0x00) -> 0x1000 (tag 0x01)
        // to close first_cycle_reg single-beat completion (Block #71) and
        // toggle addr[15:13,4:2], tag[7:0], and status_len[8].
        run_short_wr("hi",  16'h801C, 8'hFF, 200);
        run_short_wr("mid", 16'h6004, 8'h00, 200);
        run_short_wr("lo",  16'h1000, 8'h01, 500);

        phase.drop_objection(this, "Completed S2MM_03 Multi-Burst Write Test");
    endtask : run_phase

endclass : dma_wr_multiburst_test

`endif // DMA_WR_MULTIBURST_TEST_SV
