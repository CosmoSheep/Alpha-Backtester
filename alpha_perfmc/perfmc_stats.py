import pandas as pd
import numpy as np
from ..utils.tools import *
from ..utils.path_manager import *
import os

def qcut_row(row):
    try:
        return pd.qcut(row, 10, labels = range(1,11), duplicates='drop').reindex(row.index)
    except:
        return pd.Series([pd.NA] * len(row), index=row.index)

def get_layer(score_series, lag):
    layer = score_series.apply(lambda row: qcut_row(row), axis = 1)\
                        .shift(lag)\
                        .stack()\
                        .rename('layer')\
                        .to_frame()

    return layer


def layer_ret(layer_df, ret_df):
    merge_df = layer_df.merge(ret_df, on = ['date', 'code'], how = 'inner')\
                       .sort_index()\
                       .dropna()
    pivot_df = merge_df.pivot_table(index = 'date', columns = 'layer', values = 'return', aggfunc = np.mean)

    return pivot_df



# def alpha_score_layer(fig, alpha_config, alpha_name, config_name, plot = True, ret = False):
#     alphas = pd.DataFrame()
#     alpha_path = os.path.join(alpha_save_path, alpha_name, config_name, alpha_config['univ'])
#
#     # load scores
#     for file_name in os.listdir(alpha_path):
#         file = os.path.join(alpha_path, file_name)
#         cur = load_pkl_file(file)
#         alphas = pd.concat([alphas, cur])
#
#     history = loader_1min_daily('1min', alpha_config['start_date'], alpha_config['end_date'])
#     history['return'] = history['adj_close'].unstack().pct_change().stack()
#
#     alphas['layer_lag2'] = alphas['alpha'].unstack()\
#                                            .apply(lambda row: qcut_row(row), axis = 1)\
#                                            .shift(2)\
#                                            .stack()
#
#     corr_df = alphas[['layer_lag2']].merge(history[['return']], on = ['date', 'code'], how = 'inner')\
#                                     .sort_index()\
#                                     .dropna()
#
#     corr_pvt = corr_df.pivot_table(values = 'return', index = 'date', columns = 'layer_lag2', aggfunc=np.mean)
#
#     corr_pvt = corr_pvt.mean().plot(kind='bar', ax = fig)
#
#     if ret:
#         return corr_pvt




