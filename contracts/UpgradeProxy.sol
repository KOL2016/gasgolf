// SPDX-License-Identifier: MIT
pragma solidity ^0.8.30;

/// @title UpgradeProxy
/// @notice EIP-1967-style proxy runtime used as a GasGolf benchmark task.
/// Implementation and admin addresses live in the standard EIP-1967 slots;
/// unknown selectors are delegated to the implementation slot.
contract UpgradeProxy {
    // bytes32(uint256(keccak256("eip1967.proxy.implementation")) - 1)
    bytes32 private constant _IMPLEMENTATION_SLOT =
        0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc;
    // bytes32(uint256(keccak256("eip1967.proxy.admin")) - 1)
    bytes32 private constant _ADMIN_SLOT =
        0xb53127684a568b3173ae13b9f8a6016e0191628effe4121313aa70060f8fb2bf;

    function implementation() external view returns (address impl) {
        assembly {
            impl := sload(_IMPLEMENTATION_SLOT)
        }
    }

    function admin() external view returns (address adm) {
        assembly {
            adm := sload(_ADMIN_SLOT)
        }
    }

    fallback() external payable {
        assembly {
            let impl := sload(_IMPLEMENTATION_SLOT)
            calldatacopy(0, 0, calldatasize())
            let ok := delegatecall(gas(), impl, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            if iszero(ok) {
                revert(0, returndatasize())
            }
            return(0, returndatasize())
        }
    }

    receive() external payable {}
}