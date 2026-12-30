module thermotwin_monitor_system (
    input wire clk,
    input wire reset,
    input wire start,
    input wire miso,
    input wire [7:0] fault_status,

    output wire [23:0] temperature_data,
    output wire signed [18:0] temperature_raw,
    output wire signed [31:0] temperature_milli_celsius,

    output wire low_temp,
    output wire normal,
    output wire warning,
    output wire critical,

    output wire cj_range,
    output wire tc_range,
    output wire cj_high,
    output wire cj_low,
    output wire tc_high,
    output wire tc_low,
    output wire over_under_voltage,
    output wire open_circuit,
    output wire any_fault,

    output wire mosi,
    output wire sclk,
    output wire cs_n,
    output wire busy,
    output wire done
);

    // SPI acquisition and temperature decoding
    max31856_reader_system reader_system (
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

    // Temperature alarm classification
    temperature_alarm alarm (
        .temperature_milli_celsius(temperature_milli_celsius),
        .low_temp(low_temp),
        .normal(normal),
        .warning(warning),
        .critical(critical)
    );

    // Sensor fault detection
    max31856_fault_detector fault_detector (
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

endmodule