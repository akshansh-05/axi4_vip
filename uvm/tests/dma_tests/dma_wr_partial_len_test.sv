// File: dma_wr_partial_len_test.sv
// Description: Feature Test for S2MM_06: Non-Word-Multiple Transfer Length & Final WSTRB Mask.
//              Verifies partial transfer lengths where the final beat contains fewer
//              than 4 valid bytes, ensuring correct WSTRB deassertion on trailing byte lanes.

`ifndef DMA_WR_PARTIAL_LEN_TEST_SV
`define DMA_WR_PARTIAL_LEN_TEST_SV

class dma_wr_partial_len_test extends dma_base_test;

    typedef dma_wr_desc_partial_len_seq #(ADDR_WIDTH, LEN_WIDTH, TAG_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) wr_desc_seq_type;
    typedef axis_packet_seq             #(DATA_WIDTH, STRB_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH)            axis_pkt_seq_type;

    `uvm_component_utils(dma_wr_partial_len_test)

    function new(string name = "dma_wr_partial_len_test", uvm_component parent = null);
        super.new(name, parent);
    endfunction : new

    // Helper task to launch a single partial-length write descriptor + stream packet
    task automatic run_partial_wr(
        string               iter_name,
        bit [15:0]           addr,
        int unsigned         buf_len,
        int unsigned         num_beats,
        bit [STRB_WIDTH-1:0] last_keep,
        bit [7:0]            tag,
        int unsigned         settle_delay
    );
        wr_desc_seq_type  wr_desc_seq;
        axis_pkt_seq_type axis_pkt_seq;

        `uvm_info(get_type_name(), $sformatf("%s: dest_addr = 0x%04h, buffer_len = %0dB, stream = %0d beats (last_keep=4'b%04b), tag = 0x%02h",
                  iter_name, addr, buf_len, num_beats, last_keep, tag), UVM_LOW)

        wr_desc_seq = wr_desc_seq_type::type_id::create($sformatf("wr_desc_%s", iter_name));
        wr_desc_seq.dest_addr  = addr;
        wr_desc_seq.buffer_len = buf_len;
        wr_desc_seq.xfer_tag   = tag;

        axis_pkt_seq = axis_pkt_seq_type::type_id::create($sformatf("axis_pkt_%s", iter_name));
        axis_pkt_seq.num_packets              = 1;
        axis_pkt_seq.min_beats                = num_beats;
        axis_pkt_seq.max_beats                = num_beats;
        axis_pkt_seq.forced_last_keep         = last_keep;
        axis_pkt_seq.force_full_last_keep     = (last_keep == {STRB_WIDTH{1'b1}});
        axis_pkt_seq.max_delay                = 0;
        axis_pkt_seq.inter_packet_delay       = 0;
        axis_pkt_seq.inter_beat_delay         = 0;
        axis_pkt_seq.initial_delay            = 0;
        axis_pkt_seq.enable_random_beat_delay = 0;

        fork
            wr_desc_seq.start(env.dma_wr_desc_agent.seqr);
            axis_pkt_seq.start(env.axis_wr_agent.seqr);
        join
        #(settle_delay);
    endtask : run_partial_wr

    virtual task run_phase(uvm_phase phase);
        wr_desc_seq_type  wr_desc_seq;
        axis_pkt_seq_type axis_pkt_seq;

        phase.raise_objection(this, "Starting S2MM_06 Partial Length Write Test");

        `uvm_info(get_type_name(), "Starting S2MM_06 Partial Length Write Test (3 Sub-Iterations: 13B, 14B, 15B)", UVM_LOW)

        // Sub-iteration 1: buffer_len = 13B (rem = 1B, expected final WSTRB = 4'b0001, tag = 0x08)
        // Stream VIP drives 13 bytes across 4 beats: 3 full beats (12B) + 1 partial beat (1B, forced_last_keep = 4'b0001)
        // DMA DUT maps 13 bytes across 4 AXI beats (AWLEN = 3): Beats 0..2 WSTRB = 4'b1111, Beat 3 WSTRB = 4'b0001
        `uvm_info(get_type_name(), "Sub-iteration 1: dest_addr = 0x2000, buffer_len = 13B (rem=1B), tag = 0x08", UVM_LOW)
        wr_desc_seq = wr_desc_seq_type::type_id::create("wr_desc_seq_iter1");
        wr_desc_seq.dest_addr  = 16'h2000;
        wr_desc_seq.buffer_len = 13;
        wr_desc_seq.xfer_tag   = 8'h08;

        axis_pkt_seq = axis_pkt_seq_type::type_id::create("axis_pkt_seq_iter1");
        axis_pkt_seq.num_packets              = 1;
        axis_pkt_seq.min_beats                = 4;
        axis_pkt_seq.max_beats                = 4;
        axis_pkt_seq.forced_last_keep         = 4'b0001;
        axis_pkt_seq.max_delay                = 0;
        axis_pkt_seq.inter_packet_delay       = 0;
        axis_pkt_seq.inter_beat_delay         = 0;
        axis_pkt_seq.initial_delay            = 0;
        axis_pkt_seq.enable_random_beat_delay = 0;

        fork
            begin
                wr_desc_seq.start(env.dma_wr_desc_agent.seqr);
            end
            begin
                axis_pkt_seq.start(env.axis_wr_agent.seqr);
            end
        join
        #400;

        // Sub-iteration 2: buffer_len = 14B (rem = 2B, expected final WSTRB = 4'b0011, tag = 0x09)
        // Stream VIP drives 14 bytes across 4 beats: 3 full beats (12B) + 1 partial beat (2B, forced_last_keep = 4'b0011)
        // DMA DUT maps 14 bytes across 4 AXI beats (AWLEN = 3): Beats 0..2 WSTRB = 4'b1111, Beat 3 WSTRB = 4'b0011
        `uvm_info(get_type_name(), "Sub-iteration 2: dest_addr = 0x2000, buffer_len = 14B (rem=2B), tag = 0x09", UVM_LOW)
        wr_desc_seq = wr_desc_seq_type::type_id::create("wr_desc_seq_iter2");
        wr_desc_seq.dest_addr  = 16'h2000;
        wr_desc_seq.buffer_len = 14;
        wr_desc_seq.xfer_tag   = 8'h09;

        axis_pkt_seq = axis_pkt_seq_type::type_id::create("axis_pkt_seq_iter2");
        axis_pkt_seq.num_packets              = 1;
        axis_pkt_seq.min_beats                = 4;
        axis_pkt_seq.max_beats                = 4;
        axis_pkt_seq.forced_last_keep         = 4'b0011;
        axis_pkt_seq.max_delay                = 0;
        axis_pkt_seq.inter_packet_delay       = 0;
        axis_pkt_seq.inter_beat_delay         = 0;
        axis_pkt_seq.initial_delay            = 0;
        axis_pkt_seq.enable_random_beat_delay = 0;

        fork
            begin
                wr_desc_seq.start(env.dma_wr_desc_agent.seqr);
            end
            begin
                axis_pkt_seq.start(env.axis_wr_agent.seqr);
            end
        join
        #400;

        // Sub-iteration 3: buffer_len = 15B (rem = 3B, expected final WSTRB = 4'b0111, tag = 0x0A)
        // Stream VIP drives 15 bytes across 4 beats: 3 full beats (12B) + 1 partial beat (3B, forced_last_keep = 4'b0111)
        // DMA DUT maps 15 bytes across 4 AXI beats (AWLEN = 3): Beats 0..2 WSTRB = 4'b1111, Beat 3 WSTRB = 4'b0111
        `uvm_info(get_type_name(), "Sub-iteration 3: dest_addr = 0x2000, buffer_len = 15B (rem=3B), tag = 0x0A", UVM_LOW)
        wr_desc_seq = wr_desc_seq_type::type_id::create("wr_desc_seq_iter3");
        wr_desc_seq.dest_addr  = 16'h2000;
        wr_desc_seq.buffer_len = 15;
        wr_desc_seq.xfer_tag   = 8'h0A;

        axis_pkt_seq = axis_pkt_seq_type::type_id::create("axis_pkt_seq_iter3");
        axis_pkt_seq.num_packets              = 1;
        axis_pkt_seq.min_beats                = 4;
        axis_pkt_seq.max_beats                = 4;
        axis_pkt_seq.forced_last_keep         = 4'b0111;
        axis_pkt_seq.max_delay                = 0;
        axis_pkt_seq.inter_packet_delay       = 0;
        axis_pkt_seq.inter_beat_delay         = 0;
        axis_pkt_seq.initial_delay            = 0;
        axis_pkt_seq.enable_random_beat_delay = 0;

        fork
            begin
                wr_desc_seq.start(env.dma_wr_desc_agent.seqr);
            end
            begin
                axis_pkt_seq.start(env.axis_wr_agent.seqr);
            end
        join
        #400;

        // Sub-iteration 4: 1B Exact-Fit Partial Write (1 beat, last_keep=4'b0001) -> closes Block #64
        run_partial_wr("subiter4_1b_exact",     16'h2000,  1, 1, 4'b0001, 8'h1B, 400);

        // Sub-iteration 5: 2B Partial Desc with 4B Stream (1 beat, last_keep=4'b1111) -> closes Blocks #66/#67 & Expr #14.1.2/#14.1.3
        run_partial_wr("subiter5_2b_excess_1b", 16'h2000,  2, 1, 4'b1111, 8'h1C, 400);

        // Sub-iteration 6: 13B Partial Desc with 16B Stream (4 beats, last_keep=4'b1111) -> closes Block #68
        run_partial_wr("subiter6_13b_excess",   16'h2000, 13, 4, 4'b1111, 8'h1D, 400);

        #500;
        phase.drop_objection(this, "Completed S2MM_06 Partial Length Write Test");
    endtask : run_phase

endclass : dma_wr_partial_len_test

`endif // DMA_WR_PARTIAL_LEN_TEST_SV