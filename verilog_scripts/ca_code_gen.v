
module ca_code_gen (
    input wire clk,
    input wire reset,
    input wire chip_enable,

    input wire [3:0] tap0,
    input wire [3:0] tap1,
    output wire ca_chip
);
    reg [9:0] g1 = 10'b1111111111;
    reg [9:0] g2 = 10'b1111111111;

    reg ca_chip_reg;
    assign ca_chip = ca_chip_reg;

    always @(posedge clk) begin
        if (reset) begin
                g1 <= 10'b1111111111;
                g2 <= 10'b1111111111;
        end
        else if (chip_enable) begin
            ca_chip_reg <= g1[9] ^ g2[tap0-1] ^ g2[tap1-1];

            g1 <= {g1[8:0], g1[2] ^ g1[9]};

            g2 <= {
                g2[8:0],
                g2[1] ^ g2[2] ^ g2[5] ^
                g2[7] ^ g2[8] ^ g2[9]
            };
        end
    end
endmodule
