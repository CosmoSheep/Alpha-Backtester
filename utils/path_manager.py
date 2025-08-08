
data_path = '/fs/scratch/PCON0003/osu10670/quant/Data/'
data_processor_map =  {'qishi_data':
                              {'1min':      {'data_processor': 'processor_raw_1min',            'raw_path': data_path + 'qishi_1min_zip',           'processed_path': data_path + 'processed/1min'},
                              '1min_agg':   {'data_processor': 'processor_raw_1min_agg',        'raw_path': data_path + 'qishi_1min_zip',           'processed_path': data_path + 'processed/1min_agg'},
                              '1min_wap':   {'data_processor': 'processor_1min_wap',            'raw_path': data_path + 'qishi_1min',               'processed_path': data_path + 'processed/1min_wap'},
                              'adj_fct':    {'data_processor': 'processor_raw_adj_fct',         'raw_path': data_path + 'other/adj_fct',            'processed_path': data_path + 'processed/adj_fct'},
                              'lmt':        {'data_processor': 'processor_raw_lmt',             'raw_path': data_path + 'other/lmt',                'processed_path': data_path + 'processed/lmt'},
                              'sw':         {'data_processor': 'processor_raw_sw',              'raw_path': data_path + 'other/sw',                 'processed_path': data_path + 'processed/sw'},
                              'mkt_val':    {'data_processor': 'processor_raw_mkt',             'raw_path': data_path + 'other/mkt_val',            'processed_path': data_path + 'processed/mkt_val'},
                              'idx':        {'data_processor': 'processor_raw_idx',             'raw_path': data_path + 'other/idx',                'processed_path': data_path + 'processed/idx'},
                              'univ':       {'data_processor': 'processor_raw_univ',            'raw_path': data_path + 'other/univ',               'processed_path': data_path + 'processed/univ'},
                              'lst_date':   {'data_processor': 'processor_raw_lst_date',        'raw_path': data_path + 'other/date/lst_date.csv',  'processed_path': data_path + 'processed/date'},
                              'halt_date':  {'data_processor': 'processor_raw_halt_date',       'raw_path': data_path + 'other/date/halt_date.csv', 'processed_path': data_path + 'processed/date'},
                              'st_date':    {'data_processor': 'processor_raw_st_date',         'raw_path': data_path + 'other/date/st_date.csv',   'processed_path': data_path + 'processed/date'},
                              'trd_date':   {'data_processor': 'processor_raw_trd_date',        'raw_path': data_path + 'other/date/trd_date.csv',  'processed_path': data_path + 'processed/date'},
                              'intraday_liq': {'data_processor': 'processor_intraday_liq',      'raw_path': data_path + 'qishi_1min_zip',           'processed_path': data_path + 'processed/intraday_liq'},
                              'liq_agg':    {'data_processor': 'processor_agg_liq',             'raw_path': data_path + 'processed/intraday_liq',   'processed_path': data_path + 'processed/liq_agg'},
                              'order_vol':  {'data_processor': 'processor_order_vol',           'raw_path': data_path + 'processed/intraday_liq',   'processed_path': data_path + 'processed/order_vol'},
                              'order_vol_agg':  {'data_processor': 'processor_order_vol_agg',   'raw_path': data_path + 'processed/order_vol',      'processed_path': data_path + 'processed/order_vol_agg'},
                              'com':        {'data_processor': 'processor_com',                 'raw_path': data_path + 'processed/com',            'processed_path': data_path + 'processed/com'},
                              'wt_com':     {'data_processor': 'processor_wt_com',              'raw_path': data_path + 'processed/wt_com',         'processed_path': data_path + 'processed/wt_com'},
                              'buy_sell':   {'data_processor': 'processor_buy_sell',            'raw_path': data_path + 'processed/intraday_liq',   'processed_path': data_path + 'processed/buy_sell'},
                              }

                        }

data_loader_map = {'qishi_data':
                        {'1min':      {'data_loader': 'loader_1min_daily',      'data_window_loader': 'loader_1min_window_daily'},
                        '1min_agg':   {'data_loader': 'loader_1min',            'data_window_loader': 'loader_1min_window'},
                        '1min_wap':   {'data_loader': 'loader_1min_wap',        'data_window_loader': 'loader_1min_wap_window'},
                        'adj_fct':    {'data_loader': 'loader_other_info',      'data_window_loader': 'loader_other_info_window'},
                        'lmt':        {'data_loader': 'loader_other_info',      'data_window_loader': 'loader_other_info_window'},
                        'sw':         {'data_loader': 'loader_other_info',      'data_window_loader': 'loader_other_info_window'},
                        'mkt_val':    {'data_loader': 'loader_other_info',      'data_window_loader': 'loader_other_info_window'},
                        'idx':        {'data_loader': 'loader_other_info',      'data_window_loader': 'loader_other_info_window'},
                        'univ':       {'data_loader': 'loader_other_info',      'data_window_loader': 'loader_other_info_window'},
                        'lst_date':   {'data_loader': 'loader_date_info'},
                        'halt_date':  {'data_loader': 'loader_date_info'},
                        'st_date':    {'data_loader': 'loader_date_info'},
                        'trd_date':   {'data_loader': 'loader_date_info'},
                        'intraday_liq': {'data_loader': 'loader_derived_date'},
                        'liq_agg':    {'data_loader': 'loader_derived_date'},
                        'order_vol':  {'data_loader': 'loader_derived_date'},
                        'order_vol_agg':  {'data_loader': 'loader_derived_date'},
                        'buy_sell':   {'data_loader': 'loader_derived_date'}
                        }
                  }

# alpha_calc_map = {'alpha_000': {'alpha_calculator_path': '/Users/heyang/QR_Qishi/Analysis/data_loader/alphas', 'alpha_save_path': '/Users/heyang/QR_Qishi/Data/processed/alpha/alpha_000'}
#
#                 }
alpha_save_path = data_path + 'processed/alpha'
alpha_calc_path =  '/users/PCON0003/osu10670/Qishi_QR/Analysis/backtester/alphas'
alpha_config_path = '/users/PCON0003/osu10670/Qishi_QR/Analysis/backtester/alphas/config'

history_return_path = '/fs/scratch/PCON0003/osu10670/quant/Data/processed/return/return.pkl'
