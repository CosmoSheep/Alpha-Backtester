from .alpha_helpers import *
from multiprocessing import Pool
import statsmodels.api as sm

def rolling_regression(return_df, code, window_size=200):
    print(f'Regressing on code {code}')

    # Store coefficients
    coeffs = pd.DataFrame()

    return_df = return_df[[code, 'mkt_return']].dropna()

    code_returns = return_df[code]
    market_returns = return_df['mkt_return']

    # Rolling window
    for start in range(len(code_returns) - window_size + 1):
        end = start + window_size
        # Slicing the window
        y = code_returns.iloc[start:end]
        X = market_returns[start:end]
        X = sm.add_constant(X)  # adding a constant for the intercept
        model = sm.OLS(y, X).fit()
        coeffs = pd.concat([coeffs, model.params.to_frame().T])  # Append coefficient of market returns

    coeffs.index = return_df.iloc[window_size-1:].index
    coeffs['code'] = code
    coeffs = coeffs.set_index('code', append=True)
    coeffs = coeffs.rename(columns = {'const': 'intercept', 'mkt_return' : 'beta'})
    # Return coefficients with enough NA values to align with the original DataFrame
    return coeffs

def data_prep(config, adjust = True):
    start_date = config['start_date']
    end_date = config['end_date']
    univ = config['univ']
    fields = config['input_fields']

    if fields['1min_agg']:
        df = loader_1min_daily('1min_agg', start_date, end_date, fields['1min_agg'], adjust = adjust)
        df = filter_univ(df, univ, start_date, end_date)

    if fields['other'] and 'mkt_val' in fields['other']:
        mkt_val = loader_other_info('mkt_val', start_date, end_date)
        mkt_val = filter_univ(mkt_val, univ, start_date, end_date)

    mkt_return =  mkt_val[['mkt_val']].groupby('date').sum().pct_change().rename(columns={'mkt_val':'mkt_return'}).dropna()
    return_pivot_df = df[['adj_close']].unstack()['adj_close'].pct_change()
    return_pivot_df = mkt_return.merge(return_pivot_df, on = 'date', how = 'left')

    return return_pivot_df

class alpha:
    def __init__(self, config):
        # params = config['params']
        return_pivot_df = data_prep(config, adjust=True)

        window = config['params']['window']

        self.alpha_score_df, positive_df, negative_df = self.get_alpha(return_pivot_df, window)

        # save beta info
        try:
            univ_name = config['univ']
            output_path = os.path.join(alpha_save_path, 'beta_1', f"{window}d_" + univ_name)
            output_positive = os.path.join(output_path, 'beta_positive' + '.pkl')
            output_negative = os.path.join(output_path, 'beta_negative' + '.pkl')

            directory = os.path.dirname(output_positive)
            if not os.path.exists(directory):
                os.makedirs(directory)

            save_pkl_file(output_positive, positive_df)
            save_pkl_file(output_negative, negative_df)

        except:
            pass

    def get_alpha(self, pivot_df, window = 200):
        positive_return = pivot_df[pivot_df['mkt_return'] > 0]
        negative_return = pivot_df[pivot_df['mkt_return'] < 0]
        code_list = pivot_df.columns[1:].to_list()

        tasks_positive = ((positive_return, code, window) for code in code_list)
        tasks_negative = ((negative_return, code, window) for code in code_list)

        with Pool() as pool:
            positive_df = pool.starmap_async(rolling_regression, tasks_positive)
            positive_df.wait()

        with Pool() as pool:
            negative_df = pool.starmap_async(rolling_regression, tasks_negative)
            negative_df.wait()

        positive_df = positive_df.get()
        positive_df = pd.concat(positive_df).sort_index()
        positive_df['sigma_beta'] = positive_df['beta'].rolling(window=window).std()
        positive_df['zscore_beta'] = (positive_df['beta'] - 1) / positive_df['sigma_beta']

        negative_df = negative_df.get()
        negative_df = pd.concat(negative_df).sort_index()
        negative_df['sigma_beta'] = negative_df['beta'].rolling(window=window).std()
        negative_df['zscore_beta'] = (negative_df['beta'] - 1) / negative_df['sigma_beta']

        df = pd.DataFrame([], index = positive_df.index.union(negative_df.index))
        df_p = df.merge(positive_df[['zscore_beta']], on = ['date', 'code'], how = 'left').unstack().fillna(method='ffill', axis=0)
        df_n = df.merge(negative_df[['zscore_beta']], on = ['date', 'code'], how = 'left').unstack().fillna(method='ffill', axis=0)
        return_df = (df_p - df_n).stack().rename(columns = {'zscore_beta':'alpha'}).dropna()

        # df_p = df.merge(positive_df[['beta']], on = ['date', 'code'], how = 'left').unstack().fillna(method='ffill')
        # df_n = df.merge(negative_df[['beta']], on = ['date', 'code'], how = 'left').unstack().fillna(method='ffill')
        # return_df = (df_p - df_n).stack().rename(columns = {'beta':'alpha'}).dropna()

        return return_df, positive_df, negative_df
