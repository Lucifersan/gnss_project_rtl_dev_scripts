import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

from sim_scripts import prn_generation as prn

@cocotb.test()
async def ca_code_gen_test(dut):
    # Start a 10ns period clock on dut.clk in the background
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    # Advance 3 clock cycles and verify count
    for sv in range(1, 33):
        expected = prn.generate_ca_codes(sv)
        taps = prn.TWO_TAP[sv - 1]
        tap0 = taps.T0 
        tap1 = taps.T1

        dut.reset.value = 1
        dut.chip_enable.value = 0
        dut.tap0.value = tap0
        dut.tap1.value = tap1

        await RisingEdge(dut.clk)
        dut.reset.value = 0
        actual = 0
        dut.chip_enable.value = 1

        await RisingEdge(dut.clk)
        
        for i in range(1023):
            await RisingEdge(dut.clk)
            actual = (actual << 1) | int(dut.ca_chip.value)

        assert actual == expected, (
            f"Taps ({tap0}, {tap1}): "
            f"expected {expected:1023b}, got {actual:1023b}"
        )
        dut.chip_enable.value = 0
        # print(f"{actual:1023b}")

        dut._log.info(f"Taps ({tap0}, {tap1}): PASS")
        # assert dut.count.value == expected, f"Expected {expected}, got {dut.count.value}"
