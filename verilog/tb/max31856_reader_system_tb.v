`timescale 1ns/1ps

module max31856_reader_system_tb;

    reg clk;
    reg reset;
    reg start;

    wire [23:0] temperature_data;
    wire signed [18:0] temperature_raw;
    wire signed [31:0] temperature_milli_celsius;

    wire mosi, miso, sclk, cs_n;
    wire busy, done;

    reg transaction_completed = 0;

    integer passed_tests = 0;
    integer failed_tests = 0;

    max31856_reader_system dut (
        .clk(clk),
        .reset(reset),
        .start(start),
        .miso(miso),
        .temperature_data(temperature_data),
        .temperature_raw(temperature_raw),
        .temperature_milli_celsius(temperature_milli_celsius),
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

    always @(posedge clk) begin
        if (done)
            transaction_completed <= 1;
    end

    task test_temperature;

        input [23:0] sensor_data;
        input [31:0] expected_milli_celsius;
        input [8*20:1] test_name;

        begin

            sensor.temperature_register = sensor_data;

            transaction_completed = 0;

            #20;
            start = 1;

            #10;
            start = 0;

            wait(transaction_completed == 1);

            #10;

            $display("------------------------------------");
            $display("Test: %0s", test_name);

            $display("Raw Data: %h", temperature_data);

            $display("Temperature: %0d milliC",
                     temperature_milli_celsius);

            $display("Expected: %0d milliC",
                     $signed(expected_milli_celsius));

            if (temperature_data == sensor_data &&
                temperature_milli_celsius ==
                $signed(expected_milli_celsius)) begin

                $display("RESULT: PASS");
                passed_tests = passed_tests + 1;

            end
            else begin

                $display("RESULT: FAIL");
                failed_tests = failed_tests + 1;

            end

            #20;

        end

    endtask

    initial begin

        $dumpfile("verilog/sim/reader_system.vcd");
        $dumpvars(0, max31856_reader_system_tb);

        clk = 0;
        reset = 1;
        start = 0;

        #20;
        reset = 0;

        // Test 1: 50°C
        test_temperature(24'h032000, 32'd50000, "50 Celsius");

        // Test 2: 100°C
        test_temperature(24'h064000, 32'd100000, "100 Celsius");

        // Test 3: 150°C
        test_temperature(24'h096000, 32'd150000, "150 Celsius");

        // Test 4: -1°C
        test_temperature(24'hFFF000, 32'hFFFFFC18, "Minus 1 Celsius");

        // Test 5: 25.5°C
        test_temperature(24'h019800, 32'd25500, "25.5 Celsius");

        // Final report
        $display("");
        $display("====================================");
        $display("THERMOTWIN MULTI-TEMPERATURE TEST");
        $display("====================================");

        $display("Total Tests : 5");
        $display("Passed      : %0d", passed_tests);
        $display("Failed      : %0d", failed_tests);

        if (failed_tests == 0)
            $display("OVERALL RESULT: ALL TESTS PASSED");
        else
            $display("OVERALL RESULT: TESTS FAILED");

        $display("====================================");

        #20;
        $finish;

    end

    initial begin

        #100000;
        $display("ERROR: Simulation timeout");
        $finish;

    end

endmodule