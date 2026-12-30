module temperature_alarm (
    input wire signed [31:0] temperature_milli_celsius,

    output reg low_temp,
    output reg normal,
    output reg warning,
    output reg critical
);

    always @(*) begin

        low_temp = 0;
        normal = 0;
        warning = 0;
        critical = 0;

        if (temperature_milli_celsius < 50000)
            low_temp = 1;

        else if (temperature_milli_celsius < 100000)
            normal = 1;

        else if (temperature_milli_celsius < 150000)
            warning = 1;

        else
            critical = 1;

    end

endmodule