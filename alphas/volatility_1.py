from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window_vol = config['params']['window_vol']

        self.alpha_score_df = self.get_alpha(df, window_vol)

    def get_alpha(self, df, window_vol = 60):
        df['return'] = df['adj_close'].unstack().pct_change().stack()
        df[f"{window_vol}d_vol"] = df['return'].unstack().rolling(window_vol).std().stack()

        return_df = df[[f"{window_vol}d_vol"]]
        return_df = return_df.rename(columns={f"{window_vol}d_vol": "alpha"})

        return return_df