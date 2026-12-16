// SPDX-License-Identifier: MIT
pragma solidity ^0.8.30;

/// @title MiniVault
/// @notice Simplified ERC-4626-style vault runtime used as a GasGolf task.
contract MiniVault {
    uint256 public totalAssets;
    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;

    function previewDeposit(uint256 assets) public view returns (uint256) {
        if (totalSupply == 0) {
            return assets;
        }
        return (assets * totalSupply) / totalAssets;
    }

    function previewWithdraw(uint256 shares) public view returns (uint256) {
        if (totalSupply == 0) {
            return 0;
        }
        return (shares * totalAssets) / totalSupply;
    }

    function deposit(uint256 assets) external returns (uint256 shares) {
        require(assets > 0, "ZERO_ASSETS");
        shares = previewDeposit(assets);
        require(shares > 0, "ZERO_SHARES");
        balanceOf[msg.sender] += shares;
        totalSupply += shares;
        totalAssets += assets;
        return shares;
    }
}