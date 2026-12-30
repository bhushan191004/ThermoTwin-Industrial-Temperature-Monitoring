`timescale 1ns/1ps

module spi_master_tb;

    reg clk;
    reg reset;
    reg start;

    reg [7:0] tx_data;
    reg [1:0] byte_count;

    reg miso;

    wire [23:0] rx_data;
    wire mosi;
    wire sclk;
    wire cs_n;
    wire busy;
    wire done;

    spi_master #(
        .CLK_DIV(2)
    ) dut (
        .clk(clk),
        .reset(reset),
        .start(start),
        .tx_data(tx_data),
        .byte_count(byte_count),
        .miso(miso),
        .rx_data(rx_data),
        .mosi(mosi),
        .sclk(sclk),
        .cs_n(cs_n),
        .busy(busy),
        .done(done)
    );

    always #5 clk = ~clk;

    // Simulated sensor response: 12 34 56
    reg [23:0] sensor_data = 24'h123456;
    integer bit_position = 0;

    always @(posedge sclk) begin
        if (!cs_n && bit_position < 24) begin
            miso <= sensor_data[23-bit_position];
            bit_position = bit_position + 1;
        end
    end

    initial begin

        $dumpfile("verilog/sim/spi_multibyte.vcd");
        $dumpvars(0, spi_master_tb);

        clk = 0;
        reset = 1;
        start = 0;
        miso = 0;

        tx_data = 8'h0C;
        byte_count = 2;

        #20;
        reset = 0;

        #20;
        start = 1;

        #10;
        start = 0;

        wait(done == 1);

        #10;

        $display("==============================");
        $display("MULTI-BYTE SPI TEST");
        $display("EXPECTED: 123456");
        $display("RECEIVED: %h", rx_data);
        $display("==============================");

        if (rx_data == 24'h123456)
            $display("TEST PASSED");
        else
            $display("TEST FAILED");

        #20;
        $finish;

    end

endmodule