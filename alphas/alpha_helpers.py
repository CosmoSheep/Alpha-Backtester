from backtester.utils.loaders import *
from backtester.utils.tools import *

def data_prep(config, adjust = True):
    start_date = config['start_date']
    end_date = config['end_date']
    univ = config['univ']
    fields = config['input_fields']

    if '1min_agg' in fields:
        df = loader_1min_daily('1min_agg', start_date, end_date, fields['1min_agg'], adjust = adjust)

    if 'liq_agg' in fields:
        df = loader_liquidity_agg('liq_agg', start_date, end_date, fields['liq_agg'])

    if ('other' in fields) and 'mkt_val' in fields['other']:
        mkt_val = loader_other_info('mkt_val', start_date, end_date)
        df = df.merge(mkt_val, on = ['date', 'code'], how = 'left')
    # df['return'] = df['adj_close'].groupby('code').pct_change()
    if '1min_wap' in fields:
        df = loader_1min_wap('1min_wap', start_date, end_date, fields['1min_wap'], adjust = False)

    df = filter_univ(df, univ, start_date, end_date)
    df.dropna(inplace=True)

    return df

def get_alpha_score(alpha_calc, df, params):
    code_list = df.index.get_level_values('code').unique().to_list()
    tasks = ((df.query(f'code == {i}'), params,) for i in code_list)

    with Pool() as pool:
        alpha_df = pool.starmap_async(alpha_calc, tasks)
        alpha_df.wait()

    alpha_df = alpha_df.get()

    alpha_df = pd.concat(alpha_df).sort_index()

    return alpha_df

