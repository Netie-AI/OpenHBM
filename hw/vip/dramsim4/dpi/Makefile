# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
#
# Build the DRAMsim4 shared library (DPI-C / ctypes surface).
# Requires a host C++11 toolchain (g++ or clang++). Not commercial EDA.
#
#   make -C hw/vip/dramsim4/dpi
#   -> build/libdramsim4_dpi.so  (or .dylib / .dll)

REPO_ROOT := $(abspath ../../../../)
DRAMSIM3  := $(REPO_ROOT)/third_party/dramsim3_ref
SRC_DIR   := $(DRAMSIM3)/src
BUILD_DIR := $(abspath ./build)

CXX      ?= g++
CXXFLAGS ?= -std=c++11 -O2 -fPIC -Wall
CPPFLAGS += -I. -I$(SRC_DIR) -I$(DRAMSIM3)/ext/headers -I$(DRAMSIM3)/ext/fmt/include
CPPFLAGS += -DFMT_HEADER_ONLY=1
LDFLAGS  += -shared

UNAME_S := $(shell uname -s 2>/dev/null || echo Unknown)
ifeq ($(UNAME_S),Darwin)
  SHLIB := $(BUILD_DIR)/libdramsim4_dpi.dylib
else ifeq ($(OS),Windows_NT)
  SHLIB := $(BUILD_DIR)/libdramsim4_dpi.dll
else
  SHLIB := $(BUILD_DIR)/libdramsim4_dpi.so
endif

DRAMSIM3_SRCS := \
  $(SRC_DIR)/bankstate.cc \
  $(SRC_DIR)/channel_state.cc \
  $(SRC_DIR)/command_queue.cc \
  $(SRC_DIR)/common.cc \
  $(SRC_DIR)/configuration.cc \
  $(SRC_DIR)/controller.cc \
  $(SRC_DIR)/dram_system.cc \
  $(SRC_DIR)/hmc.cc \
  $(SRC_DIR)/refresh.cc \
  $(SRC_DIR)/simple_stats.cc \
  $(SRC_DIR)/timing.cc \
  $(SRC_DIR)/memory_system.cc

DPI_SRCS := dramsim4_dpi.cc

.PHONY: all clean

all: $(SHLIB)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(SHLIB): $(DPI_SRCS) $(DRAMSIM3_SRCS) dramsim4_dpi.h | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $(CPPFLAGS) $(LDFLAGS) -o $@ $(DPI_SRCS) $(DRAMSIM3_SRCS)

clean:
	rm -rf $(BUILD_DIR)
