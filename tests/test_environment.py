import numpy as np
import pandas as pd


def test_pandas_available():
    assert pd.__version__ is not None


def test_numpy_available():
    assert np.__version__ is not None
