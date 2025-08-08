from .alpha_helpers import *
from backtester.utils.alpha_operators import *

class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)

        # fill 0 open values
        df.loc[df['open'] == 0, 'open'] = df.loc[df['open'] == 0, 'pre_close']

        self.alpha_score_df = self.get_alpha(df, config['window'])

    def get_alpha(self, df, window):
        # code = df.index.get_level_values('code')[0]
        # print(f'Calculating alpha for {code}')

        return_df = pd.DataFrame()

        # fiducial
        # return_df['alpha'] = rank(((df['open'] - df['pre_close']) / df['pre_close']).groupby('date'))
        # return return_df[['alpha']]

        # jump_v1
        # return_df['alpha'] = rank(((df['open'] - df['pre_close']) / df['pre_close']).groupby('date')) \
        #                     * rank(((df['close'] - df['open']) / df['open']).groupby('date')) \
        #                     * rank((grouped_df['adj_volume']))

        # jump_v2
        # return_df['alpha'] =  rank(((df['open'] - df['pre_close']) / df['pre_close']).groupby('date')) \
        #                     * rank(((df['close'] - df['open']) / df['open']).groupby('date')) \
        #                     * rank((grouped_df['turover']))

        # jump_v3
        # return_df['alpha'] =  rank(((df['open'] - df['pre_close']) / df['pre_close']).groupby('date'))\
        #                      * rank(((df['close'] - df['open']) / df['open']).groupby('date'))

        # # jump_v4
        # df['alpha'] =  rank(((df['open'] - df['pre_close']) / df['pre_close']).reset_index('date')\
        #                            .groupby('date').rolling(window=window).sum()) \

        # return df[['alpha']]

         # jump_v5
        df['alpha'] = - rank(((df['open'] - df['pre_close']) / df['pre_close']).reset_index('date')\
                                   .groupby('date').rolling(window=window).sum())
        df['alpha'] *= rank(df['turover'].groupby('date'))

        return df[['alpha']]

        # return_df.rename(columns={'adj_close': 'alpha'}, inplace=True)

        # return return_df[['alpha']]