import unittest
import numpy as np
from utils.logmmse import from_float, to_float

class TestLogMMSE(unittest.TestCase):
    def test_from_float_float64(self):
        # Testing float64 return type and value preservation
        # Note: current implementation returns a tuple (input, np.float64) which is inconsistent
        arr = np.array([0.1, 0.5, -0.3], dtype=np.float64)
        result = from_float(arr, np.float64)
        # Expected behavior after fix: return only the array
        self.assertIsInstance(result, np.ndarray)
        self.assertEqual(result.dtype, np.float64)
        np.testing.assert_allclose(result, arr)

    def test_from_float_float32(self):
        arr = np.array([0.1, 0.5, -0.3], dtype=np.float64)
        result = from_float(arr, np.float32)
        self.assertEqual(result.dtype, np.float32)
        np.testing.assert_allclose(result, arr.astype(np.float32))

    def test_from_float_uint8(self):
        # uint8: ((_input * 128) + 128).astype(np.uint8)
        # 0.0 -> 128
        # -1.0 -> 0
        # 0.9921875 -> 255 (approx)
        arr = np.array([-1.0, 0.0, 127/128], dtype=np.float64)
        result = from_float(arr, np.uint8)
        self.assertEqual(result.dtype, np.uint8)
        expected = np.array([0, 128, 255], dtype=np.uint8)
        np.testing.assert_array_equal(result, expected)

    def test_from_float_int16(self):
        # int16: (_input * 32768).astype(np.int16)
        arr = np.array([-1.0, 0.0, 32767/32768], dtype=np.float64)
        result = from_float(arr, np.int16)
        self.assertEqual(result.dtype, np.int16)
        expected = np.array([-32768, 0, 32767], dtype=np.int16)
        np.testing.assert_array_equal(result, expected)

    def test_from_float_int32(self):
        # int32: (_input * 2147483648).astype(np.int32)
        arr = np.array([-1.0, 0.0, 2147483647/2147483648], dtype=np.float64)
        result = from_float(arr, np.int32)
        self.assertEqual(result.dtype, np.int32)
        expected = np.array([-2147483648, 0, 2147483647], dtype=np.int32)
        np.testing.assert_array_equal(result, expected)

    def test_from_float_unsupported(self):
        arr = np.array([0.1], dtype=np.float64)
        with self.assertRaises(ValueError) as cm:
            from_float(arr, np.complex64)
        self.assertEqual(str(cm.exception), 'Unsupported wave file format')

    def test_to_from_float_consistency(self):
        # Test round-trip consistency for a typical audio format (int16)
        original = np.array([-32768, -1, 0, 1, 32767], dtype=np.int16)
        floated, dtype = to_float(original)
        recovered = from_float(floated, dtype)
        self.assertEqual(recovered.dtype, np.int16)
        np.testing.assert_array_equal(original, recovered)

if __name__ == '__main__':
    unittest.main()
