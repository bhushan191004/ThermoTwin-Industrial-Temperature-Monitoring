module spi_master #(
    parameter CLK_DIV = 10
)(
    input wire clk,
    input wire reset,
    input wire start,

    input wire [7:0] tx_data,
    input wire [1:0] byte_count,

    input wire miso,

    output reg [23:0] rx_data,
    output reg mosi,
    output reg sclk,
    output reg cs_n,

    output reg busy,
    output reg done
);

    reg [7:0] tx_shift;
    reg [7:0] rx_shift;

    reg [4:0] bit_count;
    reg [1:0] byte_index;
    reg [31:0] clk_count;

    reg [1:0] state;

    localparam IDLE = 2'b00;
    localparam TRANSFER = 2'b01;
    localparam FINISH = 2'b10;

    always @(posedge clk or posedge reset) begin

        if (reset) begin
            state <= IDLE;
            sclk <= 0;
            cs_n <= 1;
            mosi <= 0;
            busy <= 0;
            done <= 0;

            bit_count <= 0;
            byte_index <= 0;
            clk_count <= 0;

            tx_shift <= 0;
            rx_shift <= 0;
            rx_data <= 0;
        end

        else begin

            done <= 0;

            case (state)

                IDLE: begin
                    sclk <= 0;
                    cs_n <= 1;
                    busy <= 0;
                    clk_count <= 0;

                    if (start) begin
                        tx_shift <= tx_data;
                        rx_data <= 0;

                        bit_count <= 0;
                        byte_index <= 0;

                        cs_n <= 0;
                        busy <= 1;

                        state <= TRANSFER;
                    end
                end

                TRANSFER: begin

                    if (clk_count == CLK_DIV - 1) begin
                        clk_count <= 0;

                        if (sclk == 0) begin
                            sclk <= 1;

                            mosi <= tx_shift[7];

                            tx_shift <= {
                                tx_shift[6:0], 1'b0
                            };
                        end

                        else begin
                            sclk <= 0;

                            rx_shift <= {
                                rx_shift[6:0], miso
                            };

                            if (bit_count == 7) begin

                                rx_data[
                                    23 - byte_index*8 -: 8
                                ] <= {
                                    rx_shift[6:0], miso
                                };

                                if (byte_index == byte_count) begin
                                    state <= FINISH;
                                end

                                else begin
                                    byte_index <= byte_index + 1;
                                    bit_count <= 0;
                                    tx_shift <= 8'h00;
                                end

                            end

                            else begin
                                bit_count <= bit_count + 1;
                            end
                        end
                    end

                    else begin
                        clk_count <= clk_count + 1;
                    end
                end

                FINISH: begin
                    cs_n <= 1;
                    busy <= 0;
                    done <= 1;
                    state <= IDLE;
                end

            endcase
        end
    end

endmodule