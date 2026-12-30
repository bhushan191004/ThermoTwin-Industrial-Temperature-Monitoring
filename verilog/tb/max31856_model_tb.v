`timescale 1ns/1ps

module max31856_model_tb;

    reg clk;
    reg reset;
    reg start;

    wire [23:0] temperature_data;
    wire mosi, miso, sclk, cs_n, busy, done;

    integer sclk_edges = 0;
    integer address_bits = 0;

    reg [7:0] captured_address = 0;
    reg transaction_completed = 0;

    max31856_spi_reader #(.CLK_DIV(2)) reader (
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

    max31856_model sensor (
        .sclk(sclk),
        .cs_n(cs_n),
        .mosi(mosi),
        .miso(miso)
    );

    always #5 clk = ~clk;

    // Count SPI rising edges
    always @(posedge sclk) begin
        if (!cs_n)
            sclk_edges = sclk_edges + 1;
    end

    // Independently capture transmitted address
    always @(negedge sclk) begin
        if (!cs_n && address_bits < 8) begin
            captured_address = {
                captured_address[6:0], mosi
            };

            address_bits = address_bits + 1;
        end
    end

    // Capture completion pulse
    always @(posedge clk) begin
        if (done)
            transaction_completed <= 1;
    end

    initial begin

        $dumpfile("verilog/sim/max31856_model.vcd");
        $dumpvars(0, max31856_model_tb);

        clk = 0;
        reset = 1;
        start = 0;

        #20;
        reset = 0;

        #20;
        start = 1;

        #10;
        start = 0;

        wait(transaction_completed == 1);
        #10;

        $display("--------------------------------");
        $display("MAX31856 VERIFICATION");
        $display("--------------------------------");

        $display("Received Data : %h", temperature_data);
        $display("Expected Data : 064000");

        $display("Address Sent  : %h", captured_address);
        $display("Expected Addr : 0C");

        $display("SCLK Edges    : %0d", sclk_edges);
        $display("Expected Edges: 32");

        $display("CS_N          : %b", cs_n);

        if (temperature_data == 24'h064000 &&
            captured_address == 8'h0C &&
            sclk_edges == 32 &&
            cs_n == 1'b1)

            $display("ALL CHECKS PASSED");

        else
            $display("VERIFICATION FAILED");

        $display("--------------------------------");

        #20;
        $finish;

    end

    initial begin
        #100000;
        $display("ERROR: Simulation timeout");
        $finish;
    end

endmodule