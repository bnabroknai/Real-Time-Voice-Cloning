import numpy as np
import pytest
from vocoder.audio import amp_to_db

def test_amp_to_db_scalar():
    # Test standard values
    assert np.isclose(amp_to_db(1.0), 0.0)
    assert np.isclose(amp_to_db(10.0), 20.0)
    assert np.isclose(amp_to_db(0.1), -20.0)

def test_amp_to_db_threshold():
    # Test values around and below the 1e-5 threshold
    assert np.isclose(amp_to_db(1e-5), -100.0)
    assert np.isclose(amp_to_db(1e-6), -100.0)
    assert np.isclose(amp_to_db(0.0), -100.0)

def test_amp_to_db_vectorized():
    # Test numpy array input
    x = np.array([1.0, 10.0, 0.0])
    expected = np.array([0.0, 20.0, -100.0])
    assert np.allclose(amp_to_db(x), expected)

def test_amp_to_db_negative():
    # Negative values should be clipped to 1e-5 as well
    assert np.isclose(amp_to_db(-1.0), -100.0)
