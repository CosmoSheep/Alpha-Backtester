from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)

        self.alpha_score_df = self.get_alpha(df)

    def get_alpha(self, df):
        # v2
        df['alpha'] = df['vwap'] / df['close'] - 1

        return df[['alpha']]