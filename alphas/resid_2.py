from .alpha_helpers import *
from backtester.utils.alpha_operators import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        univ_name = config['univ']
        beta_window = config['params']['beta_window']
        resid_std_window = config['params']['resid_std_window']
        output_path = os.path.join(alpha_save_path, 'beta_1', f"{beta_window}d_" + univ_name)
        output_positive = os.path.join(output_path, 'beta_positive' + '.pkl')
        output_negative = os.path.join(output_path, 'beta_negative' + '.pkl')

        positive_df = load_pkl_file(output_positive)
        negative_df = load_pkl_file(output_negative)

        mkt_df = loader_other_info('mkt_val', config['start_date'], config['end_date'])
        mkt_df = filter_univ(mkt_df, univ_name, config['start_date'], config['end_date'])

        resid_path = os.path.join(alpha_save_path, 'resid_1', f"{beta_window}d_" + univ_name) + '/beta.pkl'
        resid_df = load_pkl_file(resid_path)

        self.alpha_score_df = self.get_alpha(positive_df, negative_df, resid_df, mkt_df, resid_std_window)


    def get_alpha(self, positive_df, negative_df, resid_df, mkt_df, resid_window):

        # v2
        # resid_df['resid_std'] = resid_df['resid'].unstack().rolling(window=resid_window).std().stack()
        #
        # df = pd.DataFrame([], index = mkt_df.index)
        # df_p = df.merge(positive_df[['beta']], on = ['date', 'code'], how = 'left')
        # df_n = df.merge(negative_df[['beta']], on = ['date', 'code'], how = 'left')
        # return_df = (df_p.merge(df_n, on = ['date', 'code'], how = 'outer', suffixes = ['_p', '_n'])\
        #                 .merge(resid_df[['resid_std']], on = ['date', 'code'], how = 'left')\
        #                 .groupby('code')\
        #                 .fillna(method='ffill', axis=0)\
        #                 .sort_index()\
        #                 .dropna())
        #
        # return_df['alpha'] = rank((return_df['beta_p'] - return_df['beta_n']).groupby('date')) \
        #                     * rank((-return_df['resid_std']).groupby('date'))
        #
        # # df_p = df.merge(positive_df[['beta']], on = ['date', 'code'], how = 'left').unstack().fillna(method='ffill')
        # # df_n = df.merge(negative_df[['beta']], on = ['date', 'code'], how = 'left').unstack().fillna(method='ffill')
        # # return_df = (df_p - df_n).stack().rename(columns = {'beta':'alpha'}).dropna()
        #
        # return return_df[['alpha']]

        # v2
        # resid_df['alpha'] = resid_df['resid'].unstack().rolling(window=resid_window).std().stack()
        #
        # return resid_df[['alpha']]

        # v1
        resid_df['resid_std'] = resid_df['resid'].unstack().rolling(window=resid_window).std().stack()
        resid_df['alpha'] = rank((-resid_df['resid_std']).groupby('date')) * rank(resid_df['beta'].groupby('date'))

        return resid_df[['alpha']]