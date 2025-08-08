from .alpha_helpers import *
import pandas as pd


class alpha:
    def __init__(self, config):
        path = config['path']
        start_date = config['start_date']
        end_date = config['end_date']

        df = loader_alpha(path, start_date, end_date)
        window = config['params']['window']

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window = 20):
        new_df = df['alpha'].unstack()\
                            .rolling(window=window, min_periods=window)\
                            .mean().stack().rename('alpha').to_frame()

        return new_df
