// File: dma_wr_unaligned_test.sv
// Description: Feature Test for S2MM_05: Unaligned Destination Address & WSTRB Lane Offsets.
//              Verifies that unaligned write destination addresses (+1, +2, +3 bytes)
//              are correctly handled across both single-burst (16B) and multi-burst (128B)
//              transfers: stream ingress contains only full words (TKEEP = 4'b1111), while
//              the DMA RTL barrel shifter aligns stream byte 0 to the target lane, masks
//              preceding WSTRB lanes, slices multi-burst first-bursts to 64 - offset bytes,
//              and flushes residual bytes across the trailing beat.

`ifndef DMA_WR_UNALIGNED_TEST_SV
`define DMA_WR_UNALIGNED_TEST_SV

class dma_wr_unaligned_test extends dma_base_test;

    typedef dma_wr_desc_unaligned_seq #(ADDR_WIDTH, LEN_WIDTH, TAG_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) wr_desc_seq_type;
    typedef axis_packet_seq           #(DATA_WIDTH, STRB_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH)            axis_pkt_seq_type;

    `uvm_component_utils(dma_wr_unaligned_test)

    function new(string name = "dma_wr_unaligned_test", uvm_component parent = null);
        super.new(name, parent);
    endfunction : new

    // Helper task to launch an unaligned S2MM descriptor + stream packet
    task automatic run_unaligned_wr(
        string               iter_name,
        bit [15:0]           addr,
        int unsigned         len_bytes,
        bit [7:0]            tag,
        int unsigned         settle_delay,
        int unsigned         stream_beats = 0,
        bit [STRB_WIDTH-1:0] last_keep    = {STRB_WIDTH{1'b1}}
    );
        wr_desc_seq_type  wr_desc_seq;
        axis_pkt_seq_type axis_pkt_seq;
        int unsigned      num_beats;

        num_beats = (stream_beats > 0) ? stream_beats : (len_bytes / (DATA_WIDTH / 8));

        `uvm_info(get_type_name(), $sformatf("%s: dest_addr = 0x%04h (+%0dB), len = %0dB (%0d stream beats, last_keep=4'b%04b), tag = 0x%02h",
                  iter_name, addr, addr[1:0], len_bytes, num_beats, last_keep, tag), UVM_LOW)

        wr_desc_seq = wr_desc_seq_type::type_id::create($sformatf("wr_desc_%s", iter_name));
        wr_desc_seq.dest_addr  = addr;
        wr_desc_seq.buffer_len = len_bytes;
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
    endtask : run_unaligned_wr

    virtual task run_phase(uvm_phase phase);
        phase.raise_objection(this, "Starting S2MM_05 Unaligned Write Test");

        `uvm_info(get_type_name(), "Starting S2MM_05 Unaligned Write Test (6 Sub-Iterations: Single-Burst 16B & Multi-Burst 128B)", UVM_LOW)

        // Part 1: Single-Burst Unaligned Transfers (16B = 4 stream beats -> 5 AXI beats)
        run_unaligned_wr("iter1_single", 16'h2001, 16,  8'h05, 400);
        run_unaligned_wr("iter2_single", 16'h2002, 16,  8'h06, 400);
        run_unaligned_wr("iter3_single", 16'h2003, 16,  8'h07, 400);

        // Part 2: Multi-Burst Unaligned Transfers (128B = 32 stream beats -> 3 AXI bursts: 64-offset, 64, offset)
        // Exercises multi-burst first-burst slicing and residual skid/shifter flush on the trailing burst.
        run_unaligned_wr("iter4_multi",  16'h3001, 128, 8'h15, 1500);
        run_unaligned_wr("iter5_multi",  16'h3002, 128, 8'h16, 1500);
        run_unaligned_wr("iter6_multi",  16'h3003, 128, 8'h17, 1500);

        // Part 3: Unaligned Multi-Burst Offset & Extra-Cycle Shifter Corners
        // iter7: 130B at 0x3001 (offset=1 < last_cycle_offset=3) -> closes Expr #7.1.1
        // iter8: 60B (15 beats) into 128B at 0x3001 flushes residual byte with !input_active_reg && !last_transfer_reg -> closes Expr #9.1.2
        run_unaligned_wr("iter7_multi_partial",     16'h3001, 130, 8'h18, 1500, 33, 4'b0011);
        run_unaligned_wr("iter8_multi_extra_flush", 16'h3001, 128, 8'h19, 1000, 15, 4'b1111);

        #500;
        phase.drop_objection(this, "Completed S2MM_05 Unaligned Write Test");
    endtask : run_phase

endclass : dma_wr_unaligned_test

`endif // DMA_WR_UNALIGNED_TEST_SV
