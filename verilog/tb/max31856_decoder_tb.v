`timescale 1ns/1ps

module max31856_decoder_tb;

    reg [23:0] raw_data;

    wire signed [18:0] temperature_raw;
    wire signed [31:0] temperature_milli_celsius;

    max31856_decoder dut (
        .raw_data(raw_data),
        .temperature_raw(temperature_raw),
        .temperature_milli_celsius(temperature_milli_celsius)
    );

    initial begin
        $dumpfile("verilog/sim/decoder.vcd");
        $dumpvars(0, max31856_decoder_tb);

        raw_data = 24'h064000;
        #10;
        $display("Raw: %h | Count: %0d | Temperature: %0d milli°C",
                 raw_data, temperature_raw, temperature_milli_celsius);

        raw_data = 24'h000000;
        #10;
        $display("Raw: %h | Count: %0d | Temperature: %0d milli°C",
                 raw_data, temperature_raw, temperature_milli_celsius);

        raw_data = 24'hFFF000;
        #10;
        $display("Raw: %h | Count: %0d | Temperature: %0d milli°C",
                 raw_data, temperature_raw, temperature_milli_celsius);

        $finish;
    end

endmodule