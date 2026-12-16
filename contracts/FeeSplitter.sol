// SPDX-License-Identifier: MIT
pragma solidity ^0.8.30;

/// @title FeeSplitter
/// @notice GasGolf bounty-split and weight-cap arithmetic kernel used as a task.
contract FeeSplitter {
    function split(uint256 amount)
        external
        pure
        returns (uint256 miner, uint256 validator, uint256 treasury)
    {
        miner = (amount * 60) / 100;
        validator = (amount * 25) / 100;
        treasury = amount - miner - validator;
    }

    function applyCap(
        uint256 rawWeight,
        uint256 totalWeight,
        uint256 capBps
    ) external pure returns (uint256 weight) {
        require(totalWeight > 0 && capBps > 0 && capBps <= 10_000, "INVALID_CAP");
        uint256 capped = (totalWeight * capBps) / 10_000;
        weight = rawWeight > capped ? capped : rawWeight;
    }
}