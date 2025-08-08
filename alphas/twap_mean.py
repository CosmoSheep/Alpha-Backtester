from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)

        self.alpha_score_df = self.get_alpha(df)

    def get_alpha(self, df):
        # v1
        # df['alpha'] = (df['twap'] - df['low']) / (df['high'] - df['low'])

        # v2
        df['alpha'] = df['twap'] / df['open']
        return df[['alpha']]