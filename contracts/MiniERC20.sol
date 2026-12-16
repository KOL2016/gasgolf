// SPDX-License-Identifier: MIT
pragma solidity ^0.8.30;

/// @title MiniERC20
/// @notice Representative ERC-20 runtime used as a GasGolf benchmark task.
/// The contract has no constructor mint, so balance-dependent calls are
/// deterministic on a fresh EVM state: zero-amount transfers succeed and any
/// positive amount reverts with INSUFFICIENT_BALANCE.
contract MiniERC20 {
    string public constant name = "GasGolf Demo Token";
    string public constant symbol = "GGT";
    uint8 public constant decimals = 18;

    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);

    function transfer(address to, uint256 amount) external returns (bool) {
        uint256 fromBalance = balanceOf[msg.sender];
        require(fromBalance >= amount, "INSUFFICIENT_BALANCE");
        unchecked {
            balanceOf[msg.sender] = fromBalance - amount;
        }
        balanceOf[to] += amount;
        emit Transfer(msg.sender, to, amount);
        return true;
    }

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        uint256 allowed = allowance[from][msg.sender];
        if (allowed != type(uint256).max) {
            require(allowed >= amount, "INSUFFICIENT_ALLOWANCE");
            unchecked {
                allowance[from][msg.sender] = allowed - amount;
            }
        }
        uint256 fromBalance = balanceOf[from];
        require(fromBalance >= amount, "INSUFFICIENT_BALANCE");
        unchecked {
            balanceOf[from] = fromBalance - amount;
        }
        balanceOf[to] += amount;
        emit Transfer(from, to, amount);
        return true;
    }
}