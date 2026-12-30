`timescale 1ns/1ps

module max31856_spi_reader_tb;

    reg clk, reset, start, miso;

    wire [23:0] temperature_data;
    wire mosi, sclk, cs_n, busy, done;

    max31856_spi_reader #(.CLK_DIV(2)) dut (
        .clk(clk),
        .reset(reset),
        .start(start),
        .miso(miso),
        .temperature_data(temperature_data),
        .mosi(mosi),
        .sclk(sclk),
        .cs_n(cs_n),
        .busy(busy),
        .done(done)
    );

    always #5 clk = ~clk;

    reg [23:0] sensor_data = 24'h064000;
    integer bit_position = 0;

    reg [7:0] captured_address = 0;
    integer address_bit_count = 0;
    integer sclk_edges = 0;

    // Simulated sensor response
    always @(posedge sclk) begin
        if (!cs_n && bit_position < 32) begin
            if (bit_position < 8)
                miso <= 0;
            else
                miso <= sensor_data[23-(bit_position-8)];

            bit_position = bit_position + 1;
        end
    end

    // Capture transmitted address
    always @(negedge sclk) begin
        if (!cs_n && address_bit_count < 8) begin
            captured_address <= {
                captured_address[6:0], mosi
            };
            address_bit_count = address_bit_count + 1;
        end
    end

    // Count SPI clock cycles
    always @(posedge sclk) begin
        if (!cs_n)
            sclk_edges = sclk_edges + 1;
    end

    initial begin

        $dumpfile("verilog/sim/max31856_reader.vcd");
        $dumpvars(0, max31856_spi_reader_tb);

        clk = 0;
        reset = 1;
        start = 0;
        miso = 0;

        #20;
        reset = 0;

        #20;
        start = 1;

        #10;
        start = 0;

        wait(done == 1);
        #10;

        $display("--------------------------------");
        $display("MAX31856 SPI READER TEST");
        $display("--------------------------------");

        $display("Received Data: %h", temperature_data);
        $display("Expected Data: 064000");
        $display("Transmitted Address: %h", captured_address);
        $display("SPI Clock Cycles: %0d", sclk_edges);

        if (temperature_data == 24'h064000 &&
            captured_address == 8'h0C &&
            sclk_edges == 32)
            $display("TEST PASSED");
        else
            $display("TEST FAILED");

        $display("--------------------------------");

        #20;
        $finish;
    end

    initial begin
        #100000;
        $display("ERROR: SPI timeout");
        $finish;
    end

endmodule