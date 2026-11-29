// File: dma_wr_4kb_split_test.sv
// Description: Feature Test for S2MM_04: 4KB Boundary Crossing Write Split.
//              Verifies that write transfers crossing a 4KB memory boundary
//              are split into legal sub-bursts at the boundary (0x3000)
//              across both single-burst (64B) and multi-burst (128B) transfers.

`ifndef DMA_WR_4KB_SPLIT_TEST_SV
`define DMA_WR_4KB_SPLIT_TEST_SV

class dma_wr_4kb_split_test extends dma_base_test;
  
  typedef dma_wr_desc_4kb_split_seq#(ADDR_WIDTH, LEN_WIDTH, TAG_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) wr_desc_seq_type;
  typedef axis_packet_seq#(DATA_WIDTH, STRB_WIDTH, ID_WIDTH, DEST_WIDTH, USER_WIDTH) axis_pkt_seq_type;
  
  `uvm_component_utils(dma_wr_4kb_split_test)
  
  function new(string name = "dma_wr_4kb_split_test", uvm_component parent = null);
    super.new(name, parent);
  endfunction : new
  
  // Helper task to launch a 4KB-boundary-crossing S2MM write transfer
  task automatic run_4kb_split_wr(string iter_name, bit[15:0] addr, int unsigned len_bytes, bit[7:0] tag, int unsigned settle_delay);
    wr_desc_seq_type wr_desc_seq;
    axis_pkt_seq_type axis_pkt_seq;
    int unsigned num_beats;
    
    num_beats = len_bytes / (DATA_WIDTH / 8);
    
    `uvm_info(get_type_name(), $sformatf("%s: dest_addr = 0x%04h, len = %0dB (%0d beats), tag = 0x%02h", iter_name, addr, len_bytes, num_beats, tag), UVM_LOW)
    
    wr_desc_seq = wr_desc_seq_type::type_id::create($sformatf("wr_desc_%s", iter_name));
    wr_desc_seq.dest_addr = addr;
    wr_desc_seq.buffer_len = len_bytes;
    wr_desc_seq.xfer_tag = tag;
    
    axis_pkt_seq = axis_pkt_seq_type::type_id::create($sformatf("axis_pkt_%s", iter_name));
    axis_pkt_seq.num_packets = 1;
    axis_pkt_seq.min_beats = num_beats;
    axis_pkt_seq.max_beats = num_beats;
    axis_pkt_seq.force_full_last_keep = 1'b1;
    axis_pkt_seq.inter_packet_delay = 0;
    axis_pkt_seq.inter_beat_delay = 0;
    
    fork
      wr_desc_seq.start(env.dma_wr_desc_agent.seqr);
      axis_pkt_seq.start(env.axis_wr_agent.seqr);
    join
    #(settle_delay);
  endtask : run_4kb_split_wr
  
  virtual task run_phase(uvm_phase phase);
    phase.raise_objection(this, "Starting S2MM_04 4KB Split Write Test");
    
    `uvm_info(get_type_name(), "Starting S2MM_04 4KB Split Write Test (64B & 128B spanning 0x2FE0 across 0x3000)", UVM_LOW)
    
    // Sub-iteration 1: 64B (16 beats) -> Burst 0: 32B (0x2FE0..0x2FFF), Burst 1: 32B (0x3000..0x301F)
    run_4kb_split_wr("iter1_64b", 16'h2FE0, 64, 8'h04, 600);
    
    // Sub-iteration 2: 128B (32 beats) -> Burst 0: 32B (0x2FE0..0x2FFF), Burst 1: 64B (0x3000..0x303F), Burst 2: 32B (0x3040..0x305F)
    // Covers near_page_end x multi_burst_len in cg_dma_wr_desc and exercises multi-burst 4KB clamp in axi_dma_wr.v.
    run_4kb_split_wr("iter2_128b", 16'h2FE0, 128, 8'h14, 1200);
    
    `uvm_info(get_type_name(), "S2MM_04 4KB Split Write transfers completed", UVM_LOW)
    
    #500;
    phase.drop_objection(this, "Completed S2MM_04 4KB Split Write Test");
  endtask : run_phase
  
endclass : dma_wr_4kb_split_test

`endif // DMA_WR_4KB_SPLIT_TEST_SV