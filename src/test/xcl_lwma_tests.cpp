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

BOOST_AUTO_TEST_SUITE_END()
