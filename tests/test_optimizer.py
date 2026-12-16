import pytest

from gasgolf.optimizer import optimize_bytecode


def test_optimizer_folds_identity_and_dup_pop():
    assert optimize_bytecode("0x805050") == "0x50"
    assert optimize_bytecode("0x60003560000160005260206000f3") == "0x5f355f5260205ff3"


def test_optimizer_rewrites_mul_and_exp_squares():
    assert optimize_bytecode("0x60026000350260005260206000f3") == "0x5f3580015f5260205ff3"
    assert optimize_bytecode("0x60026000350a60005260206000f3") == "0x5f3580025f5260205ff3"


def test_optimizer_uses_push0_and_preserves_unknown_ops():
    assert optimize_bytecode("0x60003560005260206000f3") == "0x5f355f5260205ff3"
    assert optimize_bytecode("0x600160020160005260206000f3") == "0x60016002015f5260205ff3"


def test_optimizer_handles_empty_and_rejects_truncated_push():
    assert optimize_bytecode("0x") == "0x"
    with pytest.raises(ValueError):
        optimize_bytecode("0x60")