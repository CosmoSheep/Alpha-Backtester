from loaders import *


class alpha:
	def __init__(self, univ_name, start_date, end_date):
		alpha_res = self.alpha_000(univ_name, start_date, end_date)

	def alpha_000_calc(self, data, code):
		df = data[data['code'] == code].set_index[['date', 'code']]
		df['alpha'] = df['adj_close'].pct_change().iloc[1:]

		# alpha_positive = df[df['adj_return'] >= 0]['adj_return'] / df[df['adj_return'] >= 0]['adj_return'].sum()
		# alpha_negative = df[df['adj_return'] < 0]['adj_return'] / df[df['adj_return'] < 0]['adj_return'].sum()

		# alpha_weights = pd.DataFrame({'alpha_weight': pd.concat([alpha_positive, alpha_negative])})
		
		# # save int
		# alpha_weights = (10000 * alpha_weights).astype(int)

		return df[['alpha']]

	def alpha_000(self, univ_name, start_date, end_date):
		df = loader_1min_daily('1min', start_date - pd.Timedelta(days=1), end_date, ['close'])
		adj_fct = loader_other_info('adj_fct', start_date, end_date)

		df = df.reset_index().merge(adj_fct.reset_index(), on = ['date', 'code'], how = 'left')

		# Forward adjustment
		# df['adj_close'] = (df['close'] * df['cum_adjf'] / df['cum_adjf'].iloc[0]).astype(int)
		# df['adj_volume'] = (df['volume'] / df['cum_adjf'] * df['cum_adjf'].iloc[0]).astype(int)

		# Dynamically adjustment
		df['adj_close'] = adjust_price_dynamic(df[['close']], adj_fct)
		df['adj_volume'] = adjust_price_dynamic(df[['volume']], adj_fct)

		univ = loader_other_info('univ', start_date, end_date)
		univ = univ.set_index(univ_name, append = True).query(f' @start_date < date < @end_date and {univ_name} == 1')

		stock_ids = univ.index.get_level_values('code').unique().tolist()
		# date_list = univ.index.get_level_values('date').unique().tolist()

		with Pool() as pool:
			result = pool.starmap_async(alpha_000_calc, [(df, code) for code in stock_ids])
			result.wait()

		res_df = pd.concat(result.get())
		
		return res_df





