`timescale 1ns/1ps

module thermotwin_monitor_system_tb;

    reg clk;
    reg reset;
    reg start;
    reg [7:0] fault_status;
    reg acquisition_complete;

    wire miso;

    wire [23:0] temperature_data;
    wire signed [18:0] temperature_raw;
    wire signed [31:0] temperature_milli_celsius;

    // Temperature alarm outputs
    wire low_temp;
    wire normal;
    wire warning;
    wire critical;

    // Fault detection outputs
    wire cj_range;
    wire tc_range;
    wire cj_high;
    wire cj_low;
    wire tc_high;
    wire tc_low;
    wire over_under_voltage;
    wire open_circuit;
    wire any_fault;

    // SPI signals
    wire mosi;
    wire sclk;
    wire cs_n;
    wire busy;
    wire done;

    // ThermoTwin monitoring system
    thermotwin_monitor_system dut (
        .clk(clk),
        .reset(reset),
        .start(start),
        .miso(miso),
        .fault_status(fault_status),

        .temperature_data(temperature_data),
        .temperature_raw(temperature_raw),
        .temperature_milli_celsius(temperature_milli_celsius),

        .low_temp(low_temp),
        .normal(normal),
        .warning(warning),
        .critical(critical),

        .cj_range(cj_range),
        .tc_range(tc_range),
        .cj_high(cj_high),
        .cj_low(cj_low),
        .tc_high(tc_high),
        .tc_low(tc_low),
        .over_under_voltage(over_under_voltage),
        .open_circuit(open_circuit),
        .any_fault(any_fault),

        .mosi(mosi),
        .sclk(sclk),
        .cs_n(cs_n),
        .busy(busy),
        .done(done)
    );

    // Behavioural MAX31856 sensor
    max31856_model sensor (
        .sclk(sclk),
        .cs_n(cs_n),
        .mosi(mosi),
        .miso(miso)
    );

    // 100 MHz clock
    always #5 clk = ~clk;

    // Simulation timeout
    initial begin
        #100000;

        if (acquisition_complete == 0) begin
            $display("ERROR: SPI ACQUISITION TIMEOUT");
            $finish;
        end
    end

    initial begin

        clk = 0;
        reset = 1;
        start = 0;
        fault_status = 8'h00;
        acquisition_complete = 0;

        // Waveform generation
        $dumpfile("verilog/sim/thermotwin_monitor.vcd");
        $dumpvars(0, thermotwin_monitor_system_tb);

        $display("");
        $display("====================================");
        $display("   THERMOTWIN MONITOR SYSTEM TEST");
        $display("====================================");

        // Reset
        #20;
        reset = 0;

        // Start acquisition
        #10;
        start = 1;
        #10;
        start = 0;

        // Wait for SPI completion
        wait(done == 1);

        acquisition_complete = 1;

        #10;

        // Temperature test
        $display("");
        $display("---- TEMPERATURE TEST ----");

        $display("Raw Data: %h", temperature_data);
        $display("Raw Count: %0d", temperature_raw);

        $display("Temperature: %0d milli-Celsius",
                 temperature_milli_celsius);

        if (temperature_milli_celsius == 100000)
            $display("TEMPERATURE TEST: PASS");
        else
            $display("TEMPERATURE TEST: FAIL");

        // Temperature alarm tests
$display("");
$display("---- TEMPERATURE ALARM TESTS ----");

// LOW: 25°C
force dut.temperature_milli_celsius = 25000;
#10;

if (low_temp && !normal && !warning && !critical)
    $display("LOW TEMPERATURE TEST: PASS");
else
    $display("LOW TEMPERATURE TEST: FAIL");

release dut.temperature_milli_celsius;

// NORMAL: 75°C
force dut.temperature_milli_celsius = 75000;
#10;

if (normal && !low_temp && !warning && !critical)
    $display("NORMAL TEMPERATURE TEST: PASS");
else
    $display("NORMAL TEMPERATURE TEST: FAIL");

release dut.temperature_milli_celsius;

// WARNING: 100°C
force dut.temperature_milli_celsius = 100000;
#10;

if (warning && !low_temp && !normal && !critical)
    $display("WARNING TEMPERATURE TEST: PASS");
else
    $display("WARNING TEMPERATURE TEST: FAIL");

release dut.temperature_milli_celsius;

// CRITICAL: 150°C
force dut.temperature_milli_celsius = 150000;
#10;

if (critical && !low_temp && !normal && !warning)
    $display("CRITICAL TEMPERATURE TEST: PASS");
else
    $display("CRITICAL TEMPERATURE TEST: FAIL");

release dut.temperature_milli_celsius;

        // Fault detection tests
        $display("");
        $display("---- FAULT DETECTION TESTS ----");

        fault_status = 8'h00;
        #10;

        if (any_fault == 0)
            $display("NO FAULT TEST: PASS");
        else
            $display("NO FAULT TEST: FAIL");

        fault_status = 8'h01;
        #10;

        if (open_circuit && any_fault)
            $display("OPEN CIRCUIT TEST: PASS");
        else
            $display("OPEN CIRCUIT TEST: FAIL");

        fault_status = 8'h02;
        #10;

        if (over_under_voltage && any_fault)
            $display("VOLTAGE FAULT TEST: PASS");
        else
            $display("VOLTAGE FAULT TEST: FAIL");

        fault_status = 8'h08;
        #10;

        if (tc_high && any_fault)
            $display("TC HIGH TEST: PASS");
        else
            $display("TC HIGH TEST: FAIL");

        fault_status = 8'h09;
        #10;

        if (tc_high && open_circuit && any_fault)
            $display("MULTIPLE FAULT TEST: PASS");
        else
            $display("MULTIPLE FAULT TEST: FAIL");

        $display("");
        $display("====================================");
        $display("   THERMOTWIN TEST FINISHED");
        $display("====================================");

        $finish;

    end

endmodule