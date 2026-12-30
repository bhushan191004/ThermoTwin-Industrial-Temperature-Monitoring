module thermotwin_controller #(
    parameter CLK_DIV = 10
)(
    input wire clk,
    input wire reset,
    input wire start,

    input wire [7:0] tx_data,
    input wire [1:0] byte_count,
    input wire miso,

    input wire [7:0] fault_status,

    output wire [23:0] rx_data,
    output wire signed [18:0] temperature_raw,
    output wire signed [31:0] temperature_milli_celsius,

    output wire open_circuit,
    output wire over_under_voltage,
    output wire any_fault,

    output wire mosi,
    output wire sclk,
    output wire cs_n,
    output wire busy,
    output wire done
);

    // SPI Master
    spi_master #(
        .CLK_DIV(CLK_DIV)
    ) spi_unit (
        .clk(clk),
        .reset(reset),
        .start(start),
        .tx_data(tx_data),
        .byte_count(byte_count),
        .miso(miso),
        .rx_data(rx_data),
        .mosi(mosi),
        .sclk(sclk),
        .cs_n(cs_n),
        .busy(busy),
        .done(done)
    );

    // Temperature Decoder
    max31856_decoder decoder_unit (
        .raw_data(rx_data),
        .temperature_raw(temperature_raw),
        .temperature_milli_celsius(temperature_milli_celsius)
    );

    // Fault Detector
    max31856_fault_detector fault_unit (
        .fault_status(fault_status),
        .cj_range(),
        .tc_range(),
        .cj_high(),
        .cj_low(),
        .tc_high(),
        .tc_low(),
        .over_under_voltage(over_under_voltage),
        .open_circuit(open_circuit),
        .any_fault(any_fault)
    );

endmodule