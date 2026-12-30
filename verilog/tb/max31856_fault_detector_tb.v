`timescale 1ns/1ps

module max31856_fault_detector_tb;

    reg [7:0] fault_status;

    wire cj_range, tc_range;
    wire cj_high, cj_low;
    wire tc_high, tc_low;
    wire over_under_voltage;
    wire open_circuit;
    wire any_fault;

    max31856_fault_detector dut (
        .fault_status(fault_status),
        .cj_range(cj_range),
        .tc_range(tc_range),
        .cj_high(cj_high),
        .cj_low(cj_low),
        .tc_high(tc_high),
        .tc_low(tc_low),
        .over_under_voltage(over_under_voltage),
        .open_circuit(open_circuit),
        .any_fault(any_fault)
    );

    initial begin
        $dumpfile("verilog/sim/fault_detector.vcd");
        $dumpvars(0, max31856_fault_detector_tb);

        // Test 1: No fault
        fault_status = 8'b00000000;
        #10;
        $display("Test 1: Status=%b | Any Fault=%b",
                 fault_status, any_fault);

        // Test 2: Open thermocouple
        fault_status = 8'b00000001;
        #10;
        $display("Test 2: Open Circuit=%b | Any Fault=%b",
                 open_circuit, any_fault);

        // Test 3: Overvoltage / undervoltage
        fault_status = 8'b00000010;
        #10;
        $display("Test 3: Over/Under Voltage=%b | Any Fault=%b",
                 over_under_voltage, any_fault);

        // Test 4: Thermocouple high
        fault_status = 8'b00001000;
        #10;
        $display("Test 4: TC High=%b | Any Fault=%b",
                 tc_high, any_fault);

        // Test 5: Multiple faults
        fault_status = 8'b10001001;
        #10;
        $display("Test 5: Multiple Faults | Any Fault=%b",
                 any_fault);

        $finish;
    end

endmodule