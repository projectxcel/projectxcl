// Copyright (c) 2009-2010 Satoshi Nakamoto
// Copyright (c) 2009-2018 The Bitcoin Core developers
// Distributed under the MIT software license, see the accompanying
// file COPYING or http://www.opensource.org/licenses/mit-license.php.

#include <pow.h>

#include <algorithm>

#include <arith_uint256.h>
#include <chain.h>
#include <primitives/block.h>
#include <uint256.h>

unsigned int GetNextWorkRequired(const CBlockIndex* pindexLast, const CBlockHeader *pblock, const Consensus::Params& params)
{
    assert(pindexLast != nullptr);
    unsigned int nProofOfWorkLimit = UintToArith256(params.powLimit).GetCompact();

    // XCL v2: from the LWMA fork height on, retarget every block.
    if (pindexLast->nHeight + 1 >= params.nLwmaHeight) {
        if (params.fPowNoRetargeting)
            return pindexLast->nBits;
        const unsigned int nBits = LwmaCalculateNextWorkRequired(pindexLast, params);
        return pblock ? ApplyStallProtection(nBits, pindexLast, pblock->GetBlockTime(), params) : nBits;
    }

    // Only change once per difficulty adjustment interval
    if ((pindexLast->nHeight+1) % params.DifficultyAdjustmentInterval() != 0)
    {
        if (params.fPowAllowMinDifficultyBlocks)
        {
            // Special difficulty rule for testnet:
            // If the new block's timestamp is more than 2* 10 minutes
            // then allow mining of a min-difficulty block.
            if (pblock->GetBlockTime() > pindexLast->GetBlockTime() + params.nPowTargetSpacing*2)
                return nProofOfWorkLimit;
            else
            {
                // Return the last non-special-min-difficulty-rules-block
                const CBlockIndex* pindex = pindexLast;
                while (pindex->pprev && pindex->nHeight % params.DifficultyAdjustmentInterval() != 0 && pindex->nBits == nProofOfWorkLimit)
                    pindex = pindex->pprev;
                return pindex->nBits;
            }
        }
        return pindexLast->nBits;
    }

    // Go back by what we want to be 14 days worth of blocks
    // Projectxcl: This fixes an issue where a 51% attack can change difficulty at will.
    // Go back the full period unless it's the first retarget after genesis. Code courtesy of Art Forz
    int blockstogoback = params.DifficultyAdjustmentInterval()-1;
    if ((pindexLast->nHeight+1) != params.DifficultyAdjustmentInterval())
        blockstogoback = params.DifficultyAdjustmentInterval();

    // Go back by what we want to be 14 days worth of blocks
    const CBlockIndex* pindexFirst = pindexLast;
    for (int i = 0; pindexFirst && i < blockstogoback; i++)
        pindexFirst = pindexFirst->pprev;

    assert(pindexFirst);

    return CalculateNextWorkRequired(pindexLast, pindexFirst->GetBlockTime(), params);
}

unsigned int CalculateNextWorkRequired(const CBlockIndex* pindexLast, int64_t nFirstBlockTime, const Consensus::Params& params)
{
    if (params.fPowNoRetargeting)
        return pindexLast->nBits;

    // Limit adjustment step
    int64_t nActualTimespan = pindexLast->GetBlockTime() - nFirstBlockTime;
    if (nActualTimespan < params.nPowTargetTimespan/4)
        nActualTimespan = params.nPowTargetTimespan/4;
    if (nActualTimespan > params.nPowTargetTimespan*4)
        nActualTimespan = params.nPowTargetTimespan*4;

    // Retarget
    arith_uint256 bnNew;
    arith_uint256 bnOld;
    bnNew.SetCompact(pindexLast->nBits);
    bnOld = bnNew;
    // Projectxcl: intermediate uint256 can overflow by 1 bit
    const arith_uint256 bnPowLimit = UintToArith256(params.powLimit);
    bool fShift = bnNew.bits() > bnPowLimit.bits() - 1;
    if (fShift)
        bnNew >>= 1;
    bnNew *= nActualTimespan;
    bnNew /= params.nPowTargetTimespan;
    if (fShift)
        bnNew <<= 1;

    if (bnNew > bnPowLimit)
        bnNew = bnPowLimit;

    return bnNew.GetCompact();
}

// LWMA-1 by zawy12 (https://github.com/zawy12/difficulty-algorithms/issues/3).
// Linearly weighted moving average of the last N solve times; recent blocks
// count more, so difficulty follows hashrate within a few blocks instead of
// once a day. Solve times are clamped to 6*T and timestamps are forced to
// increase, which limits timestamp manipulation.
unsigned int LwmaCalculateNextWorkRequired(const CBlockIndex* pindexLast, const Consensus::Params& params)
{
    const int64_t T = params.nPowTargetSpacing;
    const int64_t N = params.nLwmaAveragingWindow;
    const int64_t k = N * (N + 1) * T / 2;
    const int64_t height = pindexLast->nHeight;
    const arith_uint256 powLimit = UintToArith256(params.powLimit);

    // Not enough history yet: stay at the easiest difficulty.
    if (height < N)
        return powLimit.GetCompact();

    arith_uint256 sumTarget;
    int64_t t = 0, j = 0;

    const CBlockIndex* blockPrevious = pindexLast->GetAncestor(height - N);
    int64_t previousTimestamp = blockPrevious->GetBlockTime();

    for (int64_t i = height - N + 1; i <= height; i++) {
        const CBlockIndex* block = pindexLast->GetAncestor(i);
        const int64_t thisTimestamp = (block->GetBlockTime() > previousTimestamp) ? block->GetBlockTime() : previousTimestamp + 1;
        const int64_t solvetime = std::min<int64_t>(6 * T, thisTimestamp - previousTimestamp);
        previousTimestamp = thisTimestamp;

        j++;
        t += solvetime * j; // weighted solve time sum

        arith_uint256 target;
        target.SetCompact(block->nBits);
        sumTarget += target / arith_uint256((uint64_t)(k * N));
    }

    arith_uint256 nextTarget = sumTarget * arith_uint256((uint64_t)t);
    if (nextTarget > powLimit)
        nextTarget = powLimit;

    return nextTarget.GetCompact();
}

// XCL v2.1 stall protection. LWMA only lowers difficulty when blocks arrive, so if
// most of the hashrate leaves at once the remaining miners could need weeks for the
// next block. If a block comes more than nPowEmergencyGap after its parent, its target
// doubles, and doubles again for every further nPowEmergencyStep, up to powLimit.
// The easier blocks then enter the LWMA window, so difficulty settles at the new
// hashrate within a few blocks. Faking a long gap needs a timestamp far in the future,
// which MAX_FUTURE_BLOCK_TIME (10 minutes) and the 5-minute peer clock limit prevent.
unsigned int ApplyStallProtection(unsigned int nBits, const CBlockIndex* pindexLast, int64_t nBlockTime, const Consensus::Params& params)
{
    if (params.nPowEmergencyGap <= 0 || params.nPowEmergencyStep <= 0)
        return nBits;
    const int64_t gap = nBlockTime - pindexLast->GetBlockTime();
    if (gap <= params.nPowEmergencyGap)
        return nBits;

    const arith_uint256 powLimit = UintToArith256(params.powLimit);
    const int64_t steps = 1 + (gap - params.nPowEmergencyGap) / params.nPowEmergencyStep;
    arith_uint256 target;
    target.SetCompact(nBits);
    if (steps >= 256 || target.bits() + steps > powLimit.bits())
        return powLimit.GetCompact();
    target <<= (unsigned int)steps;
    if (target > powLimit)
        target = powLimit;
    return target.GetCompact();
}

bool CheckProofOfWork(uint256 hash, unsigned int nBits, const Consensus::Params& params)
{
    bool fNegative;
    bool fOverflow;
    arith_uint256 bnTarget;

    bnTarget.SetCompact(nBits, &fNegative, &fOverflow);

    // Check range
    if (fNegative || bnTarget == 0 || fOverflow || bnTarget > UintToArith256(params.powLimit))
        return false;

    // Check proof of work matches claimed amount
    if (UintToArith256(hash) > bnTarget)
        return false;

    return true;
}
