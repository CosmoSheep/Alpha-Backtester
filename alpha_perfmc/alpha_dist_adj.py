import numpy as np

def mad(series, threshold = 3):
    median = np.mean(series)
    mad = np.mean((series - median).abs())

    up = median + (threshold * 1.4826 * mad)
    down = median - (threshold * 1.4826 * mad)

    clipped = series.clip(up, down)

    return clipped