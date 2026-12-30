`timescale 1ns/1ps

module thermotwin_controller_tb;

    reg clk, reset, start;
    reg [7:0] tx_data;
    reg [1:0] byte_count;
    reg miso;
    reg [7:0] fault_status;

    wire [23:0] rx_data;
    wire signed [18:0] temperature_raw;
    wire signed [31:0] temperature_milli_celsius;

    wire open_circuit;
    wire over_under_voltage;
    wire any_fault;

    wire mosi, sclk, cs_n, busy, done;

    thermotwin_controller #(.CLK_DIV(2)) dut (
        .clk(clk),
        .reset(reset),
        .start(start),
        .tx_data(tx_data),
        .byte_count(byte_count),
        .miso(miso),
        .fault_status(fault_status),
        .rx_data(rx_data),
        .temperature_raw(temperature_raw),
        .temperature_milli_celsius(temperature_milli_celsius),
        .open_circuit(open_circuit),
        .over_under_voltage(over_under_voltage),
        .any_fault(any_fault),
        .mosi(mosi),
        .sclk(sclk),
        .cs_n(cs_n),
        .busy(busy),
        .done(done)
    );

    always #5 clk = ~clk;

    reg [23:0] sensor_data = 24'h064000;
    integer bit_position = 0;
    reg transaction_completed = 0;

    always @(posedge clk) begin
        if (done)
        transaction_completed <= 1;
    end

    always @(posedge sclk) begin
        if (!cs_n && bit_position < 24) begin
            miso <= sensor_data[23-bit_position];
            bit_position = bit_position + 1;
        end
    end

    initial begin
        $dumpfile("verilog/sim/thermotwin_controller.vcd");
        $dumpvars(0, thermotwin_controller_tb);

        clk = 0;
        reset = 1;
        start = 0;
        miso = 0;
        tx_data = 8'h0C;
        byte_count = 2;
        fault_status = 0;

        #20;
        reset = 0;

        #20;
        start = 1;
        #10;
        start = 0;

        #100000;

        if (transaction_completed) begin
            $display("SPI transaction completed.");
            $display("Received Raw Data: %h", rx_data);
            $display("Temperature: %0d milliC",
                     temperature_milli_celsius);
            $display("Any Sensor Fault: %b", any_fault);

            if (rx_data == 24'h064000 &&
                temperature_milli_celsius == 100000 &&
                any_fault == 0)
                $display("INTEGRATION TEST PASSED");
            else
                $display("INTEGRATION TEST FAILED");
        end
        else begin
            $display("ERROR: SPI transaction timed out.");
            $display("busy=%b done=%b cs_n=%b", busy, done, cs_n);
        end

        $finish;
    end

endmodule