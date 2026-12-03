from dataclasses import dataclass
import numpy as np

@dataclass
class TwoTap:
    PRN: int
    T0: int
    T1: int

# got from https://navcen.uscg.gov/sites/default/files/pdf/gps/IS-GPS-200N.pdf pg 25-26
TWO_TAP = [
    TwoTap(1, 2, 6),
    TwoTap(2, 3, 7),
    TwoTap(3, 4, 8),
    TwoTap(4, 5, 9),
    TwoTap(5, 1, 9),
    TwoTap(6, 2, 10),
    TwoTap(7, 1, 8),
    TwoTap(8, 2, 9),
    TwoTap(9, 3, 10),
    TwoTap(10, 2, 3),
    TwoTap(11, 3, 4),
    TwoTap(12, 5, 6),
    TwoTap(13, 6, 7),
    TwoTap(14, 7, 8),
    TwoTap(15, 8, 9),
    TwoTap(16, 9, 10),
    TwoTap(17, 1, 4),
    TwoTap(18, 2, 5),
    TwoTap(19, 3, 6),
    TwoTap(20, 4, 7),
    TwoTap(21, 5, 8),
    TwoTap(22, 6, 9),
    TwoTap(23, 1, 3),
    TwoTap(24, 4, 6),
    TwoTap(25, 5, 7),
    TwoTap(26, 6, 8),
    TwoTap(27, 7, 9),
    TwoTap(28, 8, 10),
    TwoTap(29, 1, 6),
    TwoTap(30, 2, 7),
    TwoTap(31, 3, 8),
    TwoTap(32, 4, 9),
    TwoTap(33, 5, 10),
    TwoTap(34, 4, 10),
    TwoTap(35, 1, 7),
    TwoTap(36, 2, 8),
    TwoTap(37, 4, 10)
]

# indexes like an array; that is, startbit is the bits starting with the highest 
# of the 10 bits as the 0th bit
def get_bit(register: int, startbit: int, width: int = 1):
    mask = (1 << width) - 1
    return (register >> (10 - startbit - width)) & mask

# using two-tap method
def generate_ca_codes(prn):
    g1 = 0b11111_11111
    g2 = 0b11111_11111
    ca_code = 0b0
    
    t0 = TWO_TAP[prn-1].T0
    t1 = TWO_TAP[prn-1].T1

    for _ in range(1023):
        chip = get_bit(g1, 9) ^ get_bit(g2, t0 - 1) ^ get_bit(g2, t1 - 1)
        # chip = g1[9] ^ g2[t0 - 1] ^ g2[t1 - 1]
        ca_code = (ca_code << 1) + chip

        # g1_feedback = g1[2] ^ g1[9]
        g1_feedback = get_bit(g1, 2) ^ get_bit(g1, 9)
        # g2_feedback = g2[1] ^ g2[2] ^ g2[5] ^ g2[7] ^ g2[8] ^ g2[9]
        g2_feedback = (get_bit(g2, 1) ^ get_bit(g2, 2) ^ 
                       get_bit(g2, 5) ^ get_bit(g2, 7) ^ 
                       get_bit(g2, 8) ^ get_bit(g2, 9))

        g1 = (g1_feedback << 9) | get_bit(g1, 0, 9) & 0x3FF #g1[:9] 
        g2 = (g2_feedback << 9) | get_bit(g2, 0, 9)& 0x3FF#g2[:9]
        # g1 = (g1_feedback << 9) | (g1 >> 1) & 0x3FF
        # g2 = (g2_feedback << 9) | (g1 >> 1) & 0x3FF

    return ca_code

# using two-tap method
def generate_ca_codes_array(prn):
    g1 = 0b11111_11111
    g2 = 0b11111_11111
    ca_code = 0b0
    
    t0 = TWO_TAP[prn-1].T0
    t1 = TWO_TAP[prn-1].T1

    for _ in range(1023):
        # chip = get_bit(g1, 9) ^ get_bit(g2, t0 - 1) ^ get_bit(g2, t1 - 1)
        chip = g1[9] ^ g2[t0 - 1] ^ g2[t1 - 1]
        ca_code = (ca_code << 1) + chip

        g1_feedback = g1[2] ^ g1[9]
        # g1_feedback = get_bit(g1, 2) ^ get_bit(g1, 9)
        g2_feedback = g2[1] ^ g2[2] ^ g2[5] ^ g2[7] ^ g2[8] ^ g2[9]
        # g2_feedback = (get_bit(g2, 1) ^ get_bit(g2, 2) ^ 
        #                get_bit(g2, 5) ^ get_bit(g2, 7) ^ 
        #                get_bit(g2, 8) ^ get_bit(g2, 9))

        # g1 = (g1_feedback << 9) | get_bit(g1, 0, 9) & 0x3FF #g1[:9] 
        # g2 = (g2_feedback << 9) | get_bit(g2, 0, 9)& 0x3FF#g2[:9]
        g1 = (g1_feedback << 9) | (g1 >> 1) & 0x3FF
        g2 = (g2_feedback << 9) | (g1 >> 1) & 0x3FF

    return [-1 if x == 0 else 1 for x in ca_code]


# test with other method
def generate_ca_code_delay(prn):
    g2_delays = [
        5, 6, 7, 8, 17, 18, 139, 140, 141, 251,
        252, 254, 255, 256, 257, 258, 469, 470, 471, 472,
        473, 474, 509, 512, 513, 514, 515, 516, 859, 860,
        861, 862
    ]

    delay = g2_delays[prn - 1]

    g1 = [1] * 10
    g2 = [1] * 10

    g1_seq = []
    g2_seq = []

    # Generate the two complete sequences
    for _ in range(1023):
        g1_seq.append(g1[9])
        g2_seq.append(g2[9])

        feedback1 = g1[2] ^ g1[9]
        feedback2 = (
            g2[1] ^ g2[2] ^ g2[5]
            ^ g2[7] ^ g2[8] ^ g2[9]
        )

        g1 = [feedback1] + g1[:9]
        g2 = [feedback2] + g2[:9]

    # Apply the G2 phase delay
    ca = [
        g1_seq[i] ^ g2_seq[(i - delay) % 1023]
        for i in range(1023)
    ]

    # Convert binary chips to bipolar values
    return ca

def main():
    print(f"{generate_ca_codes(2):1023b}") 
    for i in range(1,33):
        # print(f"{generate_ca_codes(i):1023b}") 
        # print(generate_ca_codes(i) == generate_ca_code_delay(i))
        ca1 = generate_ca_codes(i)
        ca2 = generate_ca_code_delay(i)
        matches = True
        for j in range(0, 1023):
            matches &= (((ca1>>(1023-j-1))&1) == ca2[j])
        if matches:
            print(f"{i} matches")
        else:
            print(f"{i} failed")

if __name__ == "__main__":
    main()
