// Copyright (c) 2026 The Projectxcl Core developers
// Distributed under the MIT software license, see the accompanying
// file COPYING or http://www.opensource.org/licenses/mit-license.php.

#include <arith_uint256.h>
#include <chain.h>
#include <chainparams.h>
#include <pow.h>
#include <versionbits.h>
#include <test/util/setup_common.h>

#include <boost/test/unit_test.hpp>

#include <functional>
#include <vector>

BOOST_FIXTURE_TEST_SUITE(xcl_lwma_tests, BasicTestingSetup)

namespace {
// Builds a chain where block i has solve time solvetime(i) and nBits from the
// real GetNextWorkRequired, starting from `start` blocks at nStartBits.
struct TestChain {
    std::vector<CBlockIndex> blocks;
    explicit TestChain(size_t n) : blocks(n) {}
};

void BuildChain(TestChain& c, const Consensus::Params& params, int start_height, size_t prefix,
                uint32_t start_bits, const std::function<int64_t(size_t)>& solvetime)
{
    for (size_t i = 0; i < c.blocks.size(); i++) {
        CBlockIndex& b = c.blocks[i];
        b.pprev = i ? &c.blocks[i - 1] : nullptr;
        b.nHeight = start_height + i;
        b.nTime = i ? c.blocks[i - 1].nTime + solvetime(i) : 1700000000;
        if (i < prefix) {
            b.nBits = start_bits;
        } else {
            CBlockHeader h;
            h.nTime = b.nTime;
            b.nBits = GetNextWorkRequired(b.pprev, &h, params);
        }
        if (start_height == 0) b.BuildSkip(); // skip pointers need a full chain from genesis
    }
}

double Difficulty(uint32_t bits, const Consensus::Params& params)
{
    arith_uint256 t, lim = UintToArith256(params.powLimit);
    t.SetCompact(bits);
    return lim.getdouble() / t.getdouble();
}
} // namespace

BOOST_AUTO_TEST_CASE(lwma_mainnet_params)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    const auto& p = chainParams->GetConsensus();
    BOOST_CHECK_EQUAL(p.nLwmaHeight, 15000);
    BOOST_CHECK_EQUAL(p.nLwmaAveragingWindow, 90);
    BOOST_CHECK_EQUAL(p.nPowTargetSpacing, 60);
}

BOOST_AUTO_TEST_CASE(lwma_steady_state_holds)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus();
    p.nLwmaHeight = 100;
    const uint32_t bits = 0x1d00ffff; // well above the minimum difficulty
    TestChain c(400);
    BuildChain(c, p, 0, 100, bits, [](size_t) { return 60; });
    const double d0 = Difficulty(bits, p);
    const double d1 = Difficulty(c.blocks.back().nBits, p);
    BOOST_CHECK_CLOSE(d1, d0, 2.0); // within 2%
}

BOOST_AUTO_TEST_CASE(lwma_hashrate_jump_raises_difficulty_fast)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus();
    p.nLwmaHeight = 100;
    const uint32_t bits = 0x1d00ffff;
    // Blocks arrive every 6s (10x hashrate) at the old difficulty, i.e. difficulty
    // that does not keep up yet. Simulate with a fixed solve time.
    TestChain c(100 + 90);
    BuildChain(c, p, 0, 100, bits, [](size_t i) { return i < 100 ? 60 : 6; });
    const double ratio = Difficulty(c.blocks.back().nBits, p) / Difficulty(bits, p);
    BOOST_CHECK_GT(ratio, 5.0); // after one window, difficulty is up at least 5x
}

BOOST_AUTO_TEST_CASE(lwma_hashrate_drop_lowers_difficulty)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus();
    p.nLwmaHeight = 100;
    const uint32_t bits = 0x1d00ffff;
    TestChain c(100 + 30);
    BuildChain(c, p, 0, 100, bits, [](size_t i) { return i < 100 ? 60 : 600; });
    const double ratio = Difficulty(c.blocks.back().nBits, p) / Difficulty(bits, p);
    BOOST_CHECK_LT(ratio, 0.5); // 30 slow blocks already halve difficulty
}

BOOST_AUTO_TEST_CASE(lwma_never_easier_than_pow_limit)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus();
    p.nLwmaHeight = 100;
    const uint32_t limit_bits = UintToArith256(p.powLimit).GetCompact();
    TestChain c(300);
    BuildChain(c, p, 0, 100, limit_bits, [](size_t) { return 3600; });
    BOOST_CHECK_EQUAL(c.blocks.back().nBits, limit_bits);
}

BOOST_AUTO_TEST_CASE(lwma_out_of_order_timestamps_are_safe)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus();
    p.nLwmaHeight = 100;
    const uint32_t bits = 0x1d00ffff;
    // Alternate wildly negative and positive timestamps: must not overflow and
    // must stay near the steady-state difficulty (net time is still 60s/block).
    TestChain c(400);
    BuildChain(c, p, 0, 100, bits, [](size_t i) { return (i % 2) ? -300 : 420; });
    const double ratio = Difficulty(c.blocks.back().nBits, p) / Difficulty(bits, p);
    BOOST_CHECK_GT(ratio, 0.2);
    BOOST_CHECK_LT(ratio, 5.0);
}

BOOST_AUTO_TEST_CASE(lwma_not_used_before_fork_height)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus(); // fork at 15000
    const uint32_t bits = 0x1d00ffff;
    TestChain c(50);
    BuildChain(c, p, 12000, 1, bits, [](size_t) { return 1; });
    // Legacy rule: no retarget between interval boundaries, so nBits is unchanged.
    BOOST_CHECK_EQUAL(c.blocks.back().nBits, bits);
}

BOOST_AUTO_TEST_CASE(mweb_never_activates_on_mainnet)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    const auto& p = chainParams->GetConsensus();
    BOOST_CHECK(p.vDeployments[Consensus::DEPLOYMENT_MWEB].nStartTime == int64_t{Consensus::BIP9Deployment::NEVER_ACTIVE});
    // A chain well past the old activation height (17280) still reports MWEB as failed.
    TestChain c(20000);
    BuildChain(c, p, 0, 20000, 0x1e0ffff0, [](size_t) { return 60; });
    VersionBitsCache cache;
    BOOST_CHECK(VersionBitsState(&c.blocks.back(), p, Consensus::DEPLOYMENT_MWEB, cache) == ThresholdState::FAILED);
}


BOOST_AUTO_TEST_CASE(stall_protection_mainnet_params)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    const auto& p = chainParams->GetConsensus();
    BOOST_CHECK_EQUAL(p.nPowEmergencyGap, 30 * 60);
    BOOST_CHECK_EQUAL(p.nPowEmergencyStep, 5 * 60);
}

BOOST_AUTO_TEST_CASE(stall_protection_schedule)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus();
    CBlockIndex prev;
    prev.nTime = 1700000000;
    const uint32_t bits = 0x1b040000; // round mantissa so shifted targets encode exactly
    arith_uint256 base;
    base.SetCompact(bits);
    auto at = [&](int64_t gap) { arith_uint256 t; t.SetCompact(ApplyStallProtection(bits, &prev, prev.nTime + gap, p)); return t; };
    BOOST_CHECK(at(60) == base);            // normal block
    BOOST_CHECK(at(30 * 60) == base);       // exactly 30 minutes: unchanged
    BOOST_CHECK(at(30 * 60 + 1) == base * 2);
    BOOST_CHECK(at(34 * 60) == base * 2);
    BOOST_CHECK(at(35 * 60 + 1) == base * 4);
    BOOST_CHECK(at(60 * 60) == base * 128);  // 1 + 30/5 = 7 doublings
    BOOST_CHECK(at(-600) == base);           // earlier timestamp: unchanged
    // Never easier than the minimum difficulty, even after days.
    BOOST_CHECK_EQUAL(ApplyStallProtection(bits, &prev, prev.nTime + 7 * 24 * 3600, p), UintToArith256(p.powLimit).GetCompact());
    // Disabled when the gap parameter is 0.
    p.nPowEmergencyGap = 0;
    BOOST_CHECK_EQUAL(ApplyStallProtection(bits, &prev, prev.nTime + 7 * 24 * 3600, p), bits);
}

BOOST_AUTO_TEST_CASE(stall_protection_not_used_before_fork_height)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus(); // fork at 15000
    const uint32_t bits = 0x1d00ffff;
    TestChain c(10);
    BuildChain(c, p, 12000, 1, bits, [](size_t) { return 6 * 3600; });
    BOOST_CHECK_EQUAL(c.blocks.back().nBits, bits); // legacy rule ignores gaps
}

BOOST_AUTO_TEST_CASE(stall_protection_normal_chain_unchanged)
{
    // Blocks every 1-10 minutes never trigger the rule, so LWMA behaves as before.
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus();
    p.nLwmaHeight = 100;
    const uint32_t bits = 0x1d00ffff;
    TestChain with(400), without(400);
    auto st = [](size_t i) { return (int64_t)(60 + (i * 37) % 540); };
    BuildChain(with, p, 0, 100, bits, st);
    Consensus::Params off = p;
    off.nPowEmergencyGap = 0;
    BuildChain(without, off, 0, 100, bits, st);
    for (size_t i = 0; i < 400; i++) BOOST_CHECK_EQUAL(with.blocks[i].nBits, without.blocks[i].nBits);
}

namespace {
// Simulates mining with a fixed hashrate: a block is found once the accumulated
// expected work (hashrate / difficulty, integrated over time) reaches one block.
// Returns the solve times of the next `count` blocks.
std::vector<int64_t> SimulateMining(std::vector<CBlockIndex>& chain, const Consensus::Params& p, double hashrate, size_t count)
{
    std::vector<int64_t> solves;
    for (size_t n = 0; n < count; n++) {
        CBlockIndex* prev = &chain.back();
        double work = 0;
        int64_t t = 0;
        uint32_t bits = 0;
        while (work < 1.0) {
            t += 10;
            CBlockHeader h;
            h.nTime = prev->nTime + t;
            bits = GetNextWorkRequired(prev, &h, p);
            work += 10.0 * hashrate / Difficulty(bits, p);
            BOOST_REQUIRE(t < 365LL * 24 * 3600); // must not stall for a year
        }
        chain.emplace_back();
        CBlockIndex& b = chain.back();
        b.pprev = &chain[chain.size() - 2];
        b.nHeight = prev->nHeight + 1;
        b.nTime = prev->nTime + t;
        b.nBits = bits;
        solves.push_back(t);
    }
    return solves;
}
} // namespace

BOOST_AUTO_TEST_CASE(stall_protection_recovers_when_big_miner_leaves)
{
    const auto chainParams = CreateChainParams(*m_node.args, CBaseChainParams::MAIN);
    Consensus::Params p = chainParams->GetConsensus();
    p.nLwmaHeight = 100;
    // A big ASIC (difficulty 1,000,000x the minimum, one block a minute) leaves and only
    // a laptop-sized miner (1/60,000 of the hashrate) is left.
    arith_uint256 hard = UintToArith256(p.powLimit) / 1000000;
    const uint32_t bits = hard.GetCompact();
    const double big = Difficulty(bits, p) / 60.0; // difficulty units per second, 60s blocks
    std::vector<CBlockIndex> chain;
    chain.reserve(2000);
    for (int i = 0; i < 200; i++) {
        chain.emplace_back();
        CBlockIndex& b = chain.back();
        b.pprev = i ? &chain[i - 1] : nullptr;
        b.nHeight = i;
        b.nTime = 1700000000 + 60 * i;
        b.nBits = bits;
    }
    const auto solves = SimulateMining(chain, p, big / 60000.0, 300);
    int64_t first_day = 0;
    size_t blocks_first_day = 0;
    for (int64_t s : solves) { if (first_day + s > 24 * 3600) break; first_day += s; blocks_first_day++; }
    BOOST_TEST_MESSAGE("first block after " << solves[0] / 60 << " min; blocks in first 24h: " << blocks_first_day);
    BOOST_CHECK_LT(solves[0], 3 * 3600);       // first block within 3 hours
    BOOST_CHECK_GT(blocks_first_day, 50U);     // chain is moving again within a day
    // By the end, the remaining miner sees normal block times.
    int64_t tail = 0;
    for (size_t i = solves.size() - 90; i < solves.size(); i++) tail += solves[i];
    BOOST_CHECK_LT(tail / 90, 5 * 60);
    BOOST_CHECK_GT(tail / 90, 20);
    // Without stall protection the same drop stalls the chain for over a month.
    Consensus::Params off = p;
    off.nPowEmergencyGap = 0;
    CBlockIndex* last = &chain[199];
    CBlockHeader h;
    h.nTime = last->nTime + 30 * 24 * 3600;
    const double d = Difficulty(GetNextWorkRequired(last, &h, off), p);
    BOOST_CHECK_GT(d / (big / 60000.0), 30.0 * 24 * 3600); // expected time > 30 days
}

BOOST_AUTO_TEST_SUITE_END()
