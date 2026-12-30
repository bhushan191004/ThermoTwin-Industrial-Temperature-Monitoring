module max31856_fault_detector (
    input wire [7:0] fault_status,

    output wire cj_range,
    output wire tc_range,
    output wire cj_high,
    output wire cj_low,
    output wire tc_high,
    output wire tc_low,
    output wire over_under_voltage,
    output wire open_circuit,
    output wire any_fault
);

    assign cj_range            = fault_status[7];
    assign tc_range            = fault_status[6];
    assign cj_high             = fault_status[5];
    assign cj_low              = fault_status[4];
    assign tc_high             = fault_status[3];
    assign tc_low              = fault_status[2];
    assign over_under_voltage  = fault_status[1];
    assign open_circuit        = fault_status[0];

    assign any_fault = |fault_status;

endmodule