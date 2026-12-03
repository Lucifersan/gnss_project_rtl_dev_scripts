#!/usr/bin/env python

import cocotb
from cocotb.triggers import ClockCycles
from cocotb.clock import Clock

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

from sim_scripts import spinal_stream as stream
from sim_scripts.cordic_sincos_sim import CordicSinCosSim, encode_phase, decode_complex


class CordicSinCosTB:
    def __init__(self, dut):
        # super().__init__(dut, "aclk")
        self.dut = dut
        self.period = 10

        self._clk = getattr(self.dut, "aclk")
        cocotb.start_soon(Clock(self._clk, period=self.period, unit="ns").start())

        self.sim = CordicSinCosSim(dut)

        self.phase = stream.SpinalStreamSource.from_prefix(
            self.dut, "s_axis_phase", "aclk", "aresetn", axis=True
        )
        self.dout = stream.SpinalStreamSink.from_prefix(
            self.dut, "m_axis_dout", "aclk", "aresetn", axis=True
        )

    def write_phase(self, phase: int, user: int):
        # phase is 0-1023

        assert phase >= 0
        assert phase < 1024

        if phase > 2**9:
            phase

        user &= 0b111
        frame = {"tdata": [phase], "tuser": [user]}
        self.phase.write_nowait(frame)


@cocotb.test
async def test_cordic(dut):
    tb = CordicSinCosTB(dut)

    phases = [0, 5, 256, 500, 700, 1000, 1023]

    for phase in phases:
        tb.write_phase(phase, 0)

    await ClockCycles(dut.aclk, 100)

