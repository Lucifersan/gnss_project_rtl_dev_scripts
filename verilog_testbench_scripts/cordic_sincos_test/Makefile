SIM ?= icarus
TOPLEVEL_LANG ?= verilog

WAVES = 1

VERILOG_SOURCES += $(PWD)/../../gps_spinal_rtl/hw/verilog/CordicSinCos.v
COCOTB_TOPLEVEL = CordicSinCos
COCOTB_TEST_MODULES = cordic_sincos_test

include $(shell cocotb-config --makefiles)/Makefile.sim
