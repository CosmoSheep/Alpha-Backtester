import pandas as pd
import numpy as np

class Combinator:
    def __init__(self, config):
        rolling_window = config['rolling_window']

        alpha_df = load_alpha(config['alpha'])
        ic_df = load_ic(config['ic'], config['alpha'])

        ic_wt = ic_df.rolling(window=rolling_window, min_periods=1)\
                     .mean()\
                     .apply(lambda x: x / x.sum(), axis=1)

        self.combined_alpha = (alpha_df * ic_wt).sum(axis = 1).rename('alpha').to_frame()



