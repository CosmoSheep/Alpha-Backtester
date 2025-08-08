from .alpha_helpers import *


def get_mkt_return(config):
    start_date = config['start_date']
    end_date = config['end_date']
    univ = config['univ']

    mkt_val = loader_other_info('mkt_val', start_date, end_date)
    mkt_val = filter_univ(mkt_val, univ, start_date, end_date).sort_index()

    return mkt_val

class alpha:
    def __init__(self, config):
        # params = config['params']
        univ_name = config['univ']
        window = config['params']['window']
        output_path = os.path.join(alpha_save_path, 'beta_1', f"{window}d_" + univ_name)
        output_positive = os.path.join(output_path, 'beta_positive' + '.pkl')
        output_negative = os.path.join(output_path, 'beta_negative' + '.pkl')

        positive_df = load_pkl_file(output_positive)
        negative_df = load_pkl_file(output_negative)

        mkt_df = get_mkt_return(config)
        self.alpha_score_df = self.get_alpha(positive_df, negative_df, mkt_df, window)




    def get_alpha(self, positive_df, negative_df, mkt_df, window):

        df = pd.DataFrame([], index = mkt_df.index)
        df_p = df.merge(positive_df[['beta']], on = ['date', 'code'], how = 'left')
        df_n = df.merge(negative_df[['beta']], on = ['date', 'code'], how = 'left')
        return_df = (df_p.merge(df_n, on = ['date', 'code'], how = 'outer', suffixes = ['_p', '_n'])\
                        .groupby('code')\
                        .fillna(method='ffill', axis=0)\
                        .sort_index()\
                        .dropna())

        # return_df['alpha'] = rank(return_df[['beta_p']].groupby('date'))['beta_p'] \
        #                      * rank((-return_df[['beta_n']]).groupby('date'))['beta_n']
        return_df['alpha'] = return_df['beta_p'] - return_df['beta_n']


        # df_p = df.merge(positive_df[['beta']], on = ['date', 'code'], how = 'left').unstack().fillna(method='ffill')
        # df_n = df.merge(negative_df[['beta']], on = ['date', 'code'], how = 'left').unstack().fillna(method='ffill')
        # return_df = (df_p - df_n).stack().rename(columns = {'beta':'alpha'}).dropna()

        return return_df[['alpha']]
