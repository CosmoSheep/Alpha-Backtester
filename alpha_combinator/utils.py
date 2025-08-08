import numpy as np
from ..utils.tools import *

def load_alpha(**kwargs):
    '''
    :param kwargs: dictionary of alpha and their paths
    :return: df of multiple alpha values
    '''
    for alpha_name, alpha_path in kwargs.items():
        if not alpha_df:
            alpha_df = load_pkl_file(alpha_path)['alpha_score'].rename(columns={'alpha': alpha_name})
        else:
            cur = load_pkl_file(alpha_path)['alpha_score'].rename(columns={'alpha': alpha_name})
            alpha_df = alpha_df.merge(cur, on = ['date', 'code'], how = 'inner')

    alpha_df.dropna(inplace=True)

    return alpha_df

def load_ic(key = 'alpha_ic', **kwargs):
    '''
    :param kwargs: dictionary of alpha and their paths
    :return: df of multiple alpha values
    '''
    for alpha_name, alpha_path in kwargs.items():
        if not ic_df:
            ic_df = load_pkl_file(alpha_path)['pnl'][key].rename(alpha_name).to_frame()
        else:
            cur = load_pkl_file(alpha_path)['pnl'][key].rename(alpha_name).to_frame()
            ic_df = ic_df.merge(cur, on = 'date', how = 'inner')

    ic_df.dropna(inplace=True)

    return ic_df

def standardizer(df):
    return (df - df.mean()) / df.std()

def load_ret(lag = -2):
    returns = load_pkl_file(history_return_path)
    returns = returns.groupby('code').shift(lag)

    return returns
