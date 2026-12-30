module thermotwin_cocotb_top (
    input wire clk,
    input wire reset,
    input wire start,
    input wire [7:0] fault_status,

    output wire signed [31:0] temperature_milli_celsius,
    output wire low_temp,
    output wire normal,
    output wire warning,
    output wire critical,
    output wire any_fault,
    output wire busy,
    output wire done
);

    wire miso;
    wire mosi;
    wire sclk;
    wire cs_n;

    max31856_model sensor (
        .sclk(sclk),
        .cs_n(cs_n),
        .mosi(mosi),
        .miso(miso)
    );

    thermotwin_monitor_system monitor (
        .clk(clk),
        .reset(reset),
        .start(start),
        .miso(miso),
        .fault_status(fault_status),

        .temperature_data(),
        .temperature_raw(),
        .temperature_milli_celsius(temperature_milli_celsius),

        .low_temp(low_temp),
        .normal(normal),
        .warning(warning),
        .critical(critical),

        .cj_range(),
        .tc_range(),
        .cj_high(),
        .cj_low(),
        .tc_high(),
        .tc_low(),
        .over_under_voltage(),
        .open_circuit(),
        .any_fault(any_fault),

        .mosi(mosi),
        .sclk(sclk),
        .cs_n(cs_n),
        .busy(busy),
        .done(done)
    );

endmodule
