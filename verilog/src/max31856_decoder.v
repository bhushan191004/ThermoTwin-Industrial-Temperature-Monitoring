module max31856_decoder (
    input wire [23:0] raw_data,
    output wire signed [18:0] temperature_raw,
    output wire signed [31:0] temperature_milli_celsius
);

    assign temperature_raw = raw_data[23:5];

    // Use 64-bit intermediate arithmetic to prevent overflow.
    wire signed [63:0] scaled_temperature;

    assign scaled_temperature =
        $signed(temperature_raw) * 64'sd78125;

    // Convert to milli-degrees Celsius.
    assign temperature_milli_celsius =
        scaled_temperature / 64'sd10000;

endmodule