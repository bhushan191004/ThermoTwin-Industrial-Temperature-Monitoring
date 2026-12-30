module max31856_reader_system (

    input wire clk,
    input wire reset,
    input wire start,
    input wire miso,

    output wire [23:0] temperature_data,

    output wire signed [18:0] temperature_raw,

    output wire signed [31:0] temperature_milli_celsius,

    output wire mosi,
    output wire sclk,
    output wire cs_n,

    output wire busy,
    output wire done

);

    // SPI Reader
    max31856_spi_reader #(
        .CLK_DIV(2)
    ) spi_reader (

        .clk(clk),
        .reset(reset),
        .start(start),
        .miso(miso),

        .temperature_data(temperature_data),

        .mosi(mosi),
        .sclk(sclk),
        .cs_n(cs_n),

        .busy(busy),
        .done(done)

    );

    // Temperature Decoder
    max31856_decoder decoder (

        .raw_data(temperature_data),

        .temperature_raw(temperature_raw),

        .temperature_milli_celsius(
            temperature_milli_celsius
        )

    );

endmodule