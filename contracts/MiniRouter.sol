// SPDX-License-Identifier: MIT
pragma solidity ^0.8.30;

/// @title MiniRouter
/// @notice Constant-product router quote runtime used as a GasGolf task.
contract MiniRouter {
    uint256 public constant FEE_NUMERATOR = 997;
    uint256 public constant FEE_DENOMINATOR = 1000;

    function getAmountOut(
        uint256 amountIn,
        uint256 reserveIn,
        uint256 reserveOut
    ) public pure returns (uint256 amountOut) {
        require(amountIn > 0 && reserveIn > 0 && reserveOut > 0, "INVALID_RESERVES");
        uint256 amountInWithFee = amountIn * FEE_NUMERATOR;
        uint256 numerator = amountInWithFee * reserveOut;
        uint256 denominator = reserveIn * FEE_DENOMINATOR + amountInWithFee;
        amountOut = numerator / denominator;
    }

    function quote(
        address tokenIn,
        address tokenOut,
        uint256 amountIn
    ) external pure returns (address, address, uint256) {
        return (tokenIn, tokenOut, getAmountOut(amountIn, 1_000_000, 2_000_000));
    }
}