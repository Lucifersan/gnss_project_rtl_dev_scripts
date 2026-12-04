SIM ?= icarus
TOPLEVEL_LANG ?= verilog

WAVES = 1

VERILOG_SOURCES += $(PWD)/../../verilog_scripts/ca_code_gen.v
COCOTB_TOPLEVEL = ca_code_gen
COCOTB_TEST_MODULES = ca_code_gen_test

include $(shell cocotb-config --makefiles)/Makefile.sim
