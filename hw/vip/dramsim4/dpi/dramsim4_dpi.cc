// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// DRAMsim4 DPI / shared-lib bridge over vendored DRAMsim3.
//
// Cycle narrative (happy path):
//   0. dramsim4_init(cfg) loads VIP ini, stages a DRAMsim3-loadable copy
//      (HBM4 -> HBM2 protocol alias; VIP timing key aliases), builds
//      dramsim3::MemorySystem when the link includes the ref sources.
//   1. dramsim4_cmd_act opens a bank row in the BFM map.
//   2. dramsim4_cmd_rd / cmd_wr issue AddTransaction into MemorySystem and
//      schedule local CL-latency read completion for poll_read.
//   3. dramsim4_tick advances MemorySystem::ClockTick and the BFM cycle.
//   4. dramsim4_cmd_pre closes the bank row.
//
// pch maps to DRAMsim3 rank. No phy_shim tree. No commercial EDA.

#define DRAMSIM4_DPI_BUILD
#include "dramsim4_dpi.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <string>
#include <vector>

#ifdef _WIN32
#include <direct.h>
#else
#include <sys/stat.h>
#include <sys/types.h>
#endif

#include "dramsim3.h"

namespace {

struct BankKey {
    int ch;
    int pch;
    int bg;
    int ba;
    bool operator<(const BankKey& o) const {
        if (ch != o.ch) return ch < o.ch;
        if (pch != o.pch) return pch < o.pch;
        if (bg != o.bg) return bg < o.bg;
        return ba < o.ba;
    }
};

struct BankState {
    int open_row = -1;
};

struct PendingRead {
    uint64_t deadline;
    int ch;
    int pch;
    int bg;
    int ba;
    int col;
    int row;
};

struct Ctx {
    bool inited = false;
    bool use_dramsim3 = false;
    uint64_t cycle = 0;
    int cl = 24;
    int channels = 32;
    int bankgroups = 4;
    int banks_per_group = 4;
    int rows = 131072;
    int columns = 64;
    int bus_width = 64;
    int bl = 8;
    std::string staging_ini;
    std::string output_dir;
    dramsim3::MemorySystem* mem = nullptr;
    std::map<BankKey, BankState> banks;
    std::vector<PendingRead> pending_reads;
};

Ctx g_ctx;

void on_read_cb(uint64_t /*addr*/) {}
void on_write_cb(uint64_t /*addr*/) {}

std::string trim_comment(const std::string& line) {
    auto pos = line.find(';');
    if (pos == std::string::npos) {
        return line;
    }
    return line.substr(0, pos);
}

bool parse_vip_ini(const std::string& path) {
    std::ifstream in(path);
    if (!in) {
        return false;
    }
    std::string section;
    std::string line;
    while (std::getline(in, line)) {
        line = trim_comment(line);
        // strip whitespace
        while (!line.empty() && (line.front() == ' ' || line.front() == '\t')) {
            line.erase(line.begin());
        }
        while (!line.empty() && (line.back() == ' ' || line.back() == '\t' ||
                                 line.back() == '\r')) {
            line.pop_back();
        }
        if (line.empty()) {
            continue;
        }
        if (line.front() == '[' && line.back() == ']') {
            section = line.substr(1, line.size() - 2);
            continue;
        }
        auto eq = line.find('=');
        if (eq == std::string::npos) {
            continue;
        }
        std::string key = line.substr(0, eq);
        std::string val = line.substr(eq + 1);
        while (!key.empty() && (key.back() == ' ' || key.back() == '\t')) {
            key.pop_back();
        }
        while (!val.empty() && (val.front() == ' ' || val.front() == '\t')) {
            val.erase(val.begin());
        }
        auto sp = val.find(' ');
        if (sp != std::string::npos) {
            val = val.substr(0, sp);
        }
        if (section == "timing" && key == "CL") {
            g_ctx.cl = std::atoi(val.c_str());
        } else if (section == "dram_structure") {
            if (key == "bankgroups") {
                g_ctx.bankgroups = std::atoi(val.c_str());
            } else if (key == "banks_per_group") {
                g_ctx.banks_per_group = std::atoi(val.c_str());
            } else if (key == "rows") {
                g_ctx.rows = std::atoi(val.c_str());
            } else if (key == "columns") {
                g_ctx.columns = std::atoi(val.c_str());
            } else if (key == "device_width") {
                // device_width used with bus_width below
                (void)val;
            } else if (key == "BL") {
                g_ctx.bl = std::atoi(val.c_str());
            }
        } else if (section == "system") {
            if (key == "channels") {
                g_ctx.channels = std::atoi(val.c_str());
            } else if (key == "bus_width") {
                g_ctx.bus_width = std::atoi(val.c_str());
            }
        }
    }
    if (g_ctx.cl <= 0) {
        g_ctx.cl = 24;
    }
    return true;
}

// VIP ini uses HBM4 + aliased timing names; stock DRAMsim3 wants HBM2 +
// underscore keys and a 12-char address_mapping token.
bool write_staging_ini(const std::string& vip_path,
                       const std::string& staging_path) {
    std::ifstream in(vip_path);
    if (!in) {
        return false;
    }
    std::ofstream out(staging_path);
    if (!out) {
        return false;
    }
    out << "; GENERATED by dramsim4_dpi -- do not edit\n";
    out << "; Staged from VIP cfg for stock DRAMsim3 MemorySystem load.\n";
    std::string section;
    std::string line;
    while (std::getline(in, line)) {
        std::string raw = line;
        std::string stripped = trim_comment(line);
        while (!stripped.empty() &&
               (stripped.front() == ' ' || stripped.front() == '\t')) {
            stripped.erase(stripped.begin());
        }
        while (!stripped.empty() &&
               (stripped.back() == ' ' || stripped.back() == '\t' ||
                stripped.back() == '\r')) {
            stripped.pop_back();
        }
        if (!stripped.empty() && stripped.front() == '[' &&
            stripped.back() == ']') {
            section = stripped.substr(1, stripped.size() - 2);
            out << stripped << "\n";
            continue;
        }
        auto eq = stripped.find('=');
        if (eq == std::string::npos) {
            if (!stripped.empty() && stripped.front() == ';') {
                // drop long comments
            } else if (stripped.empty()) {
                out << "\n";
            }
            continue;
        }
        std::string key = stripped.substr(0, eq);
        std::string rest = stripped.substr(eq);
        while (!key.empty() && (key.back() == ' ' || key.back() == '\t')) {
            key.pop_back();
        }
        if (section == "dram_structure" && key == "protocol") {
            out << "protocol = HBM2\n";
            continue;
        }
        if (section == "system" && key == "address_mapping") {
            // Stock HBM-style 12-char map (chan in low fields after shift).
            out << "address_mapping = rorabgbachco\n";
            continue;
        }
        if (section == "timing") {
            if (key == "tCCDS") {
                out << "tCCD_S" << rest << "\n";
                continue;
            }
            if (key == "tCCDL") {
                out << "tCCD_L" << rest << "\n";
                continue;
            }
            if (key == "tRRDS") {
                out << "tRRD_S" << rest << "\n";
                continue;
            }
            if (key == "tRRDL") {
                out << "tRRD_L" << rest << "\n";
                continue;
            }
        }
        out << key << rest << "\n";
    }
    return true;
}

int clog2_u(int v) {
    int i = 0;
    int x = v;
    while (x > 1) {
        x /= 2;
        i++;
    }
    return i;
}

// Encode physical fields into a byte address DRAMsim3 will map under
// rorabgbachco after shift_bits. Field order after shift: ro ra bg ba ch co
// (see stock HBM configs). We place bits to survive AddressMapping.
uint64_t encode_hex_addr(int ch, int pch, int bg, int ba, int row, int col) {
    const int req_bytes = (g_ctx.bus_width / 8) * g_ctx.bl;
    const int shift_bits = clog2_u(req_bytes > 0 ? req_bytes : 1);
    const int col_low = clog2_u(g_ctx.bl > 0 ? g_ctx.bl : 1);
    const int actual_col_bits =
        clog2_u(g_ctx.columns > 0 ? g_ctx.columns : 1) - col_low;
    const int ch_bits = clog2_u(g_ctx.channels > 0 ? g_ctx.channels : 1);
    const int ra_bits = 1;  // pch as rank; keep one bit
    const int bg_bits = clog2_u(g_ctx.bankgroups > 0 ? g_ctx.bankgroups : 1);
    const int ba_bits =
        clog2_u(g_ctx.banks_per_group > 0 ? g_ctx.banks_per_group : 1);
    const int ro_bits = clog2_u(g_ctx.rows > 0 ? g_ctx.rows : 1);

    // Layout matching rorabgbachco from MSB after shift toward LSB:
    // ro | ra | bg | ba | ch | co
    int pos = 0;
    auto place = [&](int field, int width) -> uint64_t {
        uint64_t mask = (width >= 64) ? ~0ULL : ((1ULL << width) - 1ULL);
        uint64_t v = (static_cast<uint64_t>(field) & mask) << pos;
        pos += width;
        return v;
    };
    uint64_t packed = 0;
    packed |= place(col >> col_low, actual_col_bits > 0 ? actual_col_bits : 1);
    packed |= place(ch, ch_bits > 0 ? ch_bits : 1);
    packed |= place(ba, ba_bits > 0 ? ba_bits : 1);
    packed |= place(bg, bg_bits > 0 ? bg_bits : 1);
    packed |= place(pch, ra_bits);
    packed |= place(row, ro_bits > 0 ? ro_bits : 1);
    return packed << shift_bits;
}

void clear_ctx() {
    if (g_ctx.mem != nullptr) {
        delete g_ctx.mem;
        g_ctx.mem = nullptr;
    }
    g_ctx.banks.clear();
    g_ctx.pending_reads.clear();
    g_ctx.cycle = 0;
    g_ctx.use_dramsim3 = false;
    g_ctx.inited = false;
}

}  // namespace

extern "C" {

int dramsim4_init(const char* config_path) {
    clear_ctx();
    if (config_path == nullptr || config_path[0] == '\0') {
        return 1;
    }
    if (!parse_vip_ini(config_path)) {
        return 2;
    }

    // Staging + output next to the VIP cfg (or CWD fallback).
    std::string vip(config_path);
    std::string dir = ".";
    auto slash = vip.find_last_of("/\\");
    if (slash != std::string::npos) {
        dir = vip.substr(0, slash);
    }
    g_ctx.staging_ini = dir + "/.dramsim4_dpi_staging.ini";
    g_ctx.output_dir = dir + "/.dramsim4_dpi_out";
#ifdef _WIN32
    (void)_mkdir(g_ctx.output_dir.c_str());
#else
    (void)mkdir(g_ctx.output_dir.c_str(), 0755);
#endif

    if (!write_staging_ini(vip, g_ctx.staging_ini)) {
        return 3;
    }

    // MemorySystem AbruptExit on bad config; staging must stay loadable.
    g_ctx.mem = new dramsim3::MemorySystem(g_ctx.staging_ini, g_ctx.output_dir,
                                           on_read_cb, on_write_cb);
    g_ctx.use_dramsim3 = true;
    g_ctx.inited = true;
    return 0;
}

void dramsim4_shutdown(void) {
    clear_ctx();
}

void dramsim4_tick(void) {
    if (!g_ctx.inited) {
        return;
    }
    if (g_ctx.mem != nullptr) {
        g_ctx.mem->ClockTick();
    }
    g_ctx.cycle += 1;
}

void dramsim4_cmd_act(int ch, int pch, int bg, int ba, int row) {
    if (!g_ctx.inited) {
        return;
    }
    BankKey k{ch, pch, bg, ba};
    g_ctx.banks[k].open_row = row;
}

void dramsim4_cmd_pre(int ch, int pch, int bg, int ba) {
    if (!g_ctx.inited) {
        return;
    }
    BankKey k{ch, pch, bg, ba};
    g_ctx.banks[k].open_row = -1;
}

void dramsim4_cmd_rd(int ch, int pch, int bg, int ba, int col) {
    if (!g_ctx.inited) {
        return;
    }
    BankKey k{ch, pch, bg, ba};
    auto it = g_ctx.banks.find(k);
    if (it == g_ctx.banks.end() || it->second.open_row < 0) {
        // Invalid RD; leave pending empty (caller / SVA owns protocol checks).
        return;
    }
    const int row = it->second.open_row;
    if (g_ctx.mem != nullptr) {
        uint64_t addr = encode_hex_addr(ch, pch, bg, ba, row, col);
        if (g_ctx.mem->WillAcceptTransaction(addr, false)) {
            g_ctx.mem->AddTransaction(addr, false);
        }
    }
    PendingRead pr;
    pr.deadline = g_ctx.cycle + static_cast<uint64_t>(g_ctx.cl);
    pr.ch = ch;
    pr.pch = pch;
    pr.bg = bg;
    pr.ba = ba;
    pr.col = col;
    pr.row = row;
    g_ctx.pending_reads.push_back(pr);
}

void dramsim4_cmd_wr(int ch, int pch, int bg, int ba, int col) {
    if (!g_ctx.inited) {
        return;
    }
    BankKey k{ch, pch, bg, ba};
    auto it = g_ctx.banks.find(k);
    if (it == g_ctx.banks.end() || it->second.open_row < 0) {
        return;
    }
    const int row = it->second.open_row;
    if (g_ctx.mem != nullptr) {
        uint64_t addr = encode_hex_addr(ch, pch, bg, ba, row, col);
        if (g_ctx.mem->WillAcceptTransaction(addr, true)) {
            g_ctx.mem->AddTransaction(addr, true);
        }
    }
}

int dramsim4_poll_read(int ch, int pch, int* out_bg, int* out_ba, int* out_col,
                       int* out_row) {
    if (!g_ctx.inited) {
        return 0;
    }
    for (size_t i = 0; i < g_ctx.pending_reads.size(); ++i) {
        const PendingRead& pr = g_ctx.pending_reads[i];
        if (pr.ch == ch && pr.pch == pch && g_ctx.cycle >= pr.deadline) {
            if (out_bg) {
                *out_bg = pr.bg;
            }
            if (out_ba) {
                *out_ba = pr.ba;
            }
            if (out_col) {
                *out_col = pr.col;
            }
            if (out_row) {
                *out_row = pr.row;
            }
            g_ctx.pending_reads.erase(g_ctx.pending_reads.begin() +
                                      static_cast<std::ptrdiff_t>(i));
            return 1;
        }
    }
    return 0;
}

int dramsim4_using_dramsim3(void) {
    return (g_ctx.inited && g_ctx.use_dramsim3) ? 1 : 0;
}

uint64_t dramsim4_cycle(void) { return g_ctx.cycle; }

}  // extern "C"
