# README

sorry no actual readme rn I'm too fried

tldr:

- cocotb is used for the verilog testbench
- iverilog is my chosen rtl simulator (follow their instructions to install)
- python scripts managed through a requirements.txt and pip3, **just run setup.sh**
- working on setting up spinalhdl so I don't have to manually write data stream bus whatever verilog
- run `make` in `verilog_testbench_scripts` to run tests for now. will come up with better test structure in the future once

Ideally how this will work will be that this dev environment simply writes RTL assuming some mystery inputs from a certain other FPGA, the Zynq on the PlutoSDR, such as clock and such. There will be a splitter that feeds in the IQ signals this RTL module needs, presumably.

Current in progress modules:

- prn ca code generation using two-tap delay
- tracking module

Other things to install:

- <https://gtkwave.sourceforge.net/>
  - I used `brew install --HEAD randomplum/gtkwave/gtkwave`
  - after installing, just run `gtkwave` to use
- <https://steveicarus.github.io/iverilog/usage/installation.html>
  - (make sure you add the symlinks iverilog and vvp to /bin to alias the actual commands)
- <https://spinalhdl.github.io/SpinalDoc-RTD/master/SpinalHDL/Getting%20Started/Install%20and%20setup.html>

To build various things:

- spinalhdl to verilog: `(cd gps_spinal_rtl && sbt "runMain gps_rtl.MyTopLevelVerilog")`
