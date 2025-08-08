from .alpha_helpers import *


# note
class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window):
        # grouped_df = df[['adj_close']].reset_index('code').groupby('code', as_index=False)

        # fiducial
        ret = df[['adj_close']].groupby('code').pct_change(window)
        return_df = ret.groupby('code').pct_change(window)
        return_df = return_df.dropna().rename(columns = {'adj_close' : 'alpha'}).sort_index()
        print(return_df)

        # rank
        # ma = sma(grouped_df, window)
        #
        # return_df = ma['adj_close'].diff().diff().to_frame()
        # return_df = return_df.rename(columns = {'adj_close' : 'alpha'}).swaplevel().sort_index()


        return return_df