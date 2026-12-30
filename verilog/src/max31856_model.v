`timescale 1ns/1ps

module max31856_model (
    input wire sclk,
    input wire cs_n,
    input wire mosi,
    output reg miso
);

    reg [23:0] temperature_register;
    reg [7:0] fault_register;

    reg [7:0] address_register;
    reg [7:0] tx_shift;

    integer bit_count;
    integer data_count;

    reg [7:0] selected_address;
    reg read_operation;

    initial begin
        temperature_register = 24'h064000;
        fault_register = 8'h00;

        address_register = 0;
        selected_address = 0;
        tx_shift = 0;

        bit_count = 0;
        data_count = 0;

        read_operation = 0;
        miso = 0;
    end

    always @(posedge cs_n) begin
        bit_count = 0;
        data_count = 0;

        address_register = 0;
        selected_address = 0;
        tx_shift = 0;

        read_operation = 0;
        miso = 0;
    end

    // Capture address and transaction data
    always @(negedge sclk) begin

        if (!cs_n) begin

            if (bit_count < 8) begin

                address_register = {
                    address_register[6:0], mosi
                };

                if (bit_count == 7) begin

                    selected_address = address_register;

                    read_operation = ~address_register[7];

                    if (address_register[6:0] == 7'h0C)
                        tx_shift = temperature_register[23:16];

                    else if (address_register[6:0] == 7'h0D)
                        tx_shift = temperature_register[15:8];

                    else if (address_register[6:0] == 7'h0E)
                        tx_shift = temperature_register[7:0];

                    else if (address_register[6:0] == 7'h0F)
                        tx_shift = fault_register;

                    else
                        tx_shift = 8'h00;

                end

            end
            else begin

                data_count = data_count + 1;

                if (data_count == 8)
                    tx_shift = temperature_register[15:8];

                else if (data_count == 16)
                    tx_shift = temperature_register[7:0];

            end

            bit_count = bit_count + 1;

        end

    end

    // Send response to SPI reader
    always @(posedge sclk) begin

        if (!cs_n && bit_count >= 8 && read_operation) begin

            miso = tx_shift[7];

            tx_shift = {
                tx_shift[6:0], 1'b0
            };

        end
        else begin
            miso = 0;
        end

    end

endmodule