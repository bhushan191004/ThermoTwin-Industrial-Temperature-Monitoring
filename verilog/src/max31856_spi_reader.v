module max31856_spi_reader #(
    parameter CLK_DIV = 10
)(
    input wire clk,
    input wire reset,
    input wire start,
    input wire miso,

    output reg [23:0] temperature_data,
    output reg mosi,
    output reg sclk,
    output reg cs_n,
    output reg busy,
    output reg done
);

    reg [7:0] tx_shift;
    reg [5:0] bit_count;
    reg [31:0] clk_count;
    reg [1:0] state;

    localparam IDLE = 2'b00;
    localparam TRANSFER = 2'b01;
    localparam FINISH = 2'b10;

    always @(posedge clk or posedge reset) begin

        if (reset) begin
            state <= IDLE;
            temperature_data <= 0;
            tx_shift <= 0;
            bit_count <= 0;
            clk_count <= 0;
            mosi <= 0;
            sclk <= 0;
            cs_n <= 1;
            busy <= 0;
            done <= 0;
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
                        cs_n <= 0;
                        busy <= 1;

                        // MAX31856 temperature register address
                        tx_shift <= 8'h0C;

                        bit_count <= 0;
                        temperature_data <= 0;

                        state <= TRANSFER;
                    end
                end

                TRANSFER: begin

                    if (clk_count == CLK_DIV-1) begin

                        clk_count <= 0;

                        // Rising edge: shift MOSI data
                        if (sclk == 0) begin

                            sclk <= 1;
                            mosi <= tx_shift[7];

                            tx_shift <= {
                                tx_shift[6:0], 1'b0
                            };

                        end

                        // Falling edge: sample MISO
                        else begin

                            sclk <= 0;

                            if (bit_count >= 8) begin

                                temperature_data <= {
                                    temperature_data[22:0],
                                    miso
                                };

                            end

                            if (bit_count == 31) begin
                                state <= FINISH;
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

                default: state <= IDLE;

            endcase

        end

    end

endmodule