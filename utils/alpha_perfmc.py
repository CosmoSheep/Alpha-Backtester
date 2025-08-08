from .loaders import *
from .path_manager import *
from .alpha_calc import *
from backtester.alphas import *
from .alpha_to_portfolio import *
from .alpha_operators import *
from ..alpha_perfmc.perfmc_stats import *
from ..alpha_perfmc.alpha_dist_adj import *
from matplotlib import pyplot as plt
import seaborn as sns
import numpy as np

# cfg_dict = {'alpha_000': {'calculator': alpha_000, 'portfolio_converter': rank_demean, 'univ' : 'hs300', 'start_date': '2018-01-03', 'end_date': '2018-01-10'}}
# TODO: modify to accept multiple factors

class alpha_perfmc:
	def __init__(self):
		self.alpha_calc = AlphaCalculator()

	def get_alpha_score(self, alpha_config_list):
		# TODO: there are days alpha values are NAN and won't be saved
		try:
			alpha_scores = self.load_alpha(alpha_config_list)
			print('Successfully loaded alpha scores')
		except FileNotFoundError:
			print('Alpha scores file not found')
			# alpha_cfg = self.cfg_list
			self.alpha_calc.alpha_batch_calc(alpha_config_list)
			alpha_scores = self.load_alpha(alpha_config_list)
			# self.alpha_scores = alpha_obj.alpha_scores
		return alpha_scores

	def batch_alpha_perfmc(self, alpha_config_list):
		self.alpha_scores_dict = self.get_alpha_score(alpha_config_list)
		perfmc_dict = {}

		for alpha_config_file in alpha_config_list:
			alpha_config = load_yaml(alpha_config_file)
			alpha_name = alpha_config['alpha_name']

			for config_name, config in alpha_config['configs'].items():
				univ = config['univ']
				alpha_score = self.alpha_scores_dict[f'{alpha_name}_{config_name}']

				postfix = ''
				if 'flip_sign' in config and config['flip_sign']:
					postfix += '_flipsign'
					alpha_score = - alpha_score
				if 'no_limit' in config and config['no_limit']:
					postfix += '_nolimit'

				alpha_config_name = alpha_name + '_' + config_name
				portfolio, summary, pnl, alpha_layer_ret, portfolio_layer_ret = self.single_alpha_perfmc(alpha_config_name, config, alpha_score)

				perfmc_dict[f'{alpha_name}_{config_name}{postfix}'] = {}
				perfmc_dict[f'{alpha_name}_{config_name}{postfix}']['portfolio'] = portfolio
				perfmc_dict[f'{alpha_name}_{config_name}{postfix}']['summary'] = summary
				perfmc_dict[f'{alpha_name}_{config_name}{postfix}']['pnl'] = pnl
				perfmc_dict[f'{alpha_name}_{config_name}{postfix}']['alpha_layer_ret'] = alpha_layer_ret
				perfmc_dict[f'{alpha_name}_{config_name}{postfix}']['portfolio_layer_ret'] = portfolio_layer_ret
				perfmc_dict[f'{alpha_name}_{config_name}{postfix}']['alpha_score'] = alpha_score

				file_name = 'perfmc_' + univ + postfix + '.pkl'

				output_file = os.path.join(alpha_save_path, alpha_name, config_name, file_name)
				save_pkl_file(output_file, perfmc_dict[f'{alpha_name}_{config_name}{postfix}'])
		# config_dict = self.cfg_list[self.alpha_name]
		# self.portfolio = self.single_portfolio_perfmc(self.alpha_name, config_dict)

		# self.portfolio = pd.concat([self.portfolio, self.drawdown_calc(self.portfolio[['cum_return']])], axis = 1)
		return perfmc_dict

	def actual_portfolio_calc(self, target_portfolio, history_returns, limit):
		actual_portfolio = target_portfolio.copy()

		prev_portfolio = pd.Series(0, index = target_portfolio.columns)
		for date, cur_portfolio in actual_portfolio.iterrows():
			cur_limit = limit.loc[date]
			freeze_mask = ((cur_limit == 1) & (cur_portfolio > prev_portfolio)) | \
						  ((cur_limit == -1) & (cur_portfolio > prev_portfolio))

			actual_portfolio.loc[date] = cur_portfolio.mask(freeze_mask, prev_portfolio)
			prev_portfolio = actual_portfolio.loc[date]

		return actual_portfolio

	def single_alpha_perfmc(self, alpha_config_name, config, alpha_score):
		postfix = ''
		if 'flip_sign' in config and config['flip_sign']:
			# alpha_score = - alpha_score
			postfix += '_flipsign'
		if 'no_limit' in config and config['no_limit']:
			postfix += '_nolimit'

		print(f'Calculating performance for: {alpha_config_name}{postfix}')
		start_date = config['start_date']
		end_date = config['end_date']
		univ = config['univ']

		converter  = globals().get(config['weight_converter'], None)

		target_portfolio = self.get_target_portfolio(converter, alpha_score).unstack()['weight']
		history_returns = self.daily_return_calc(start_date, end_date, univ).unstack()['return']
		history_returns = history_returns.reindex(index=target_portfolio.index, columns=target_portfolio.columns)

		limit = self.reach_limit(start_date, end_date, univ).unstack()['close_at_limit']
		limit = limit.reindex(index=target_portfolio.index, columns=target_portfolio.columns)

		if 'no_limit' in config and config['no_limit']:
			limit.loc[:, :] = 0

		actual_portfolio = self.actual_portfolio_calc(target_portfolio, history_returns, limit)
		perfmc_df, return_df, score_pivot_layer, portfolio_pivot_layer = self.perfmc_stats_calc(alpha_config_name + postfix, actual_portfolio, history_returns, alpha_score)

		return actual_portfolio, perfmc_df, return_df, score_pivot_layer, portfolio_pivot_layer

	def perfmc_stats_calc(self, alpha_config_name, actual_portfolio, history_returns, alpha_score, return_method = 'add'):
		actual_portfolio_chg = actual_portfolio.diff()

		return_df = pd.DataFrame({}, index = actual_portfolio.index)
		return_df['return'] = (actual_portfolio.shift(1) * history_returns).sum(axis=1)
		return_df['long_return'] = (actual_portfolio.shift(1)[actual_portfolio.shift(1) > 0] * history_returns).sum(axis=1)
		return_df['short_return'] = (actual_portfolio.shift(1)[actual_portfolio.shift(1) < 0] * history_returns).sum(axis=1)

		# Directly adding returns
		return_df['Total Return'] = return_df['return'].cumsum()
		return_df['Long Return'] = return_df['long_return'].cumsum()
		return_df['Short Return'] = return_df['short_return'].cumsum()

		# Compound returns
		return_df['Compound Return'] = (1 + return_df['return']).cumprod() - 1
		return_df['Compound Long Return'] = (1 + return_df['long_return']).cumprod() - 1
		return_df['Compound Short Return'] = (1 + return_df['short_return']).cumprod() - 1

		return_df['Long Turnover'] = actual_portfolio_chg[actual_portfolio_chg > 0].sum(axis=1)
		return_df['Short Turnover'] = - actual_portfolio_chg[actual_portfolio_chg < 0].sum(axis=1)
		return_df['Turnover'] = (return_df['Long Turnover'] + return_df['Short Turnover']) / 2.

		# return_df['ic'] = actual_portfolio.shift(1).corrwith(history_returns, axis = 1)
		# return_df['rank_ic'] = actual_portfolio.shift(1).corrwith(history_returns, axis = 1, method = 'spearman')
		return_df['portfolio_ic'] = self.IC_calc(actual_portfolio, history_returns, 1, 'pearson')
		return_df['rank_ic'] = self.IC_calc(actual_portfolio, history_returns, 1, 'spearman')

		# deal with extrem values
		score = mad(alpha_score['alpha']).unstack()
		return_df['alpha_ic'] = self.IC_calc(score, history_returns, 2, 'pearson')

		mean_ic = return_df['portfolio_ic'].mean()
		std_ic = return_df['portfolio_ic'].std() / np.sqrt(len(return_df) - return_df['portfolio_ic'].isnull().sum())
		mean_a_ic = return_df['alpha_ic'].mean()
		std_a_ic = return_df['alpha_ic'].std() / np.sqrt(len(return_df) - return_df['portfolio_ic'].isnull().sum())
		mean_rank_ic = return_df['rank_ic'].mean()
		std_rank_ic = return_df['rank_ic'].std()  / np.sqrt(len(return_df) - return_df['rank_ic'].isnull().sum())

		if return_method == 'add':
			drawdown = self.drawdown_calc(return_df['Total Return'])
		if return_method == 'compound':
			drawdown = self.drawdown_calc(return_df['Compound Return'])

		max_drawdown = drawdown['max_drawdown'].iloc[-1]
		max_drawdown_duration = drawdown['drawdown_duration'].max()

		return_df = return_df.merge(drawdown[['drawdown']], on = 'date', how = 'left')

		score_layer = get_layer(alpha_score['alpha'].unstack(), 2)
		portfolio_layer = get_layer(actual_portfolio, 1)
		score_layer_ret_pivot = layer_ret(score_layer, history_returns.stack().rename('return').to_frame())
		portfolio_layer_ret_pivot = layer_ret(portfolio_layer, history_returns.stack().rename('return').to_frame())

		if return_method == 'add':
			annualized_return = self.annualized_return_calc(return_df['Total Return'], 'add')
			annualized_long_return = self.annualized_return_calc(return_df['Long Return'], 'add')
			annualized_short_return = self.annualized_return_calc(return_df['Short Return'], 'add')
		if return_method == 'compound':
			annualized_return = self.annualized_return_calc(return_df['Compound Return'], 'compound')
			annualized_long_return = self.annualized_return_calc(return_df['Compound Long Return'], 'compound')
			annualized_short_return = self.annualized_return_calc(return_df['Compound Short Return'], 'compound')


		annualized_risk = self.annualized_risk_calc(return_df['return'])
		annualized_sharpe_ratio = self.sharpe_ratio_calc(annualized_return, return_df['return'])
		long_sharpe_ratio = self.sharpe_ratio_calc(annualized_long_return, return_df['long_return'])
		short_sharpe_ratio = self.sharpe_ratio_calc(annualized_short_return, return_df['short_return'])


		# perfmc_df = pd.DataFrame({'Annualized Return': annualized_return,
		# 						  'Annualized Risk': annualized_risk,
		# 						  'Annualized Sharpe Ratio': annualized_sharpe_ratio,
		# 						  'IC': mean_ic,
		# 						  'Rank IC': mean_rank_ic,
		# 						  'Turnover': return_df['turnover'].mean(),
		# 						  'Max Drawdown': max_drawdown,
		# 						  'Max Drawdown Duration': max_drawdown_duration
		# 						 }, index = [alpha_config_name])

		perfmc_df = pd.DataFrame({'Annualized Return': f'{100 * annualized_return:.1f}%',
								  'Annualized Risk': f'{100 * annualized_risk:.1f}%',
								  'Sharpe Ratio': f'{annualized_sharpe_ratio:.1f}',
								  'IC': f'{mean_ic:.3f} ({mean_ic/std_ic:.1f}$\\sigma$)',
								  'Alpha IC': f'{mean_a_ic:.3f} ({mean_a_ic/std_a_ic:.1f}$\\sigma$)',
								  'Rank IC': f'{mean_rank_ic:.3f} ({mean_rank_ic/std_rank_ic:.1f}$\\sigma$)',
								  'Turnover': f'{return_df["Turnover"].mean():.0%}',
								  'MD': f'{100 * max_drawdown:.1f}%',
								  'MD Duration': max_drawdown_duration
								 }, index = [alpha_config_name])

		perfmc_df.index.name = 'Alpha Name'

		return perfmc_df, return_df, score_layer_ret_pivot, portfolio_layer_ret_pivot


	def perfmc_summary(self, df, title):
		display(df['summary'])
		fig, axes = plt.subplots(nrows=2, ncols=3, figsize=(14, 8))
		df['pnl'][['Total Return', 'Long Return', 'Short Return']].plot(ax = axes[0][0], title = 'Return')
		df['pnl']['drawdown'].plot(ax=axes[0][1], title = 'Drawdown')
		sns.distplot(df['pnl']['portfolio_ic'], ax = axes[0][2], kde=True, bins=20, hist=True)

		df['pnl'][['Short Turnover', 'Long Turnover']].iloc[2:].plot(ax=axes[1][0], title = 'Turnover', alpha=0.7)
		layer = pd.DataFrame({'Alpha Score': df['alpha_layer_ret'].mean(), \
								'Portfolio': df['portfolio_layer_ret'].mean()})
# df['layer_ret'].mean().plot(kind = 'bar', ax=axes[1][1], title = 'Alpha Monotone')
		layer.plot(kind = 'bar', ax = axes[1][1], title = 'Alpha Monotone')
		sns.distplot(df['alpha_score'], ax = axes[1][2], kde=True, bins=20, hist=True)

		# df['pnl']['short_turnover'].plot(ax=axes[1][1], title = 'Short-side turnovers')
		# df['pnl']['long_turnover'].plot(ax=axes[1]1], title = 'Long-side turnovers')

		axes[0][2].set_title("IC distribution")
		axes[1][2].set_title("Alpha Score Distribution")
		axes[0][0].set_title(title)

		# axes[1, 2].set_visible(False)
		plt.tight_layout()

	def load_alpha(self, alpha_config_list):
		alpha_scores = {}
		for alpha_config_file in alpha_config_list:
			alpha_config = load_yaml(alpha_config_file)
			alpha_name = alpha_config['alpha_name']

			alpha_path = os.path.join(alpha_save_path, alpha_name)
			for config_name, config in alpha_config['configs'].items():
				print(f'Loading Alpha {alpha_name}_{config_name}')
				# start_date = config['start_date']
				# end_date = config['end_date']
				# date_list = get_available_dates(start_date, end_date)
				univ = config['univ']
				dir_path = os.path.join(alpha_path, config_name , univ)
				files = os.listdir(dir_path)
				df = pd.DataFrame()

				for file in files:
					file_name = os.path.join(dir_path, file)
					tb = load_pkl_file(file_name)
					df = pd.concat([df, tb])
				# for date in date_list:
				# 	file_name = os.path.join(alpha_path, univ, date.strftime('%Y%m%d') + '.pkl')
				# 	tb = load_pkl_file(file_name)
				# 	df = pd.concat([df, tb])

				alpha_scores[f'{alpha_name}_{config_name}'] = df.sort_index()

		return alpha_scores

	def get_target_portfolio(self, converter, alpha_score, delay = 1):
		# converter = globals().get(self.portolio_converter, None)
		# alpha_scores = self.alpha_scores.sort_index()

		date_list = alpha_score.index.get_level_values('date').unique().to_list()

		tasks = [(alpha_score.loc[(date, slice(None)), :],) for date in date_list]

		with Pool() as pool:
			portfolio = pool.starmap_async(converter, tasks)
			portfolio.wait()

		portfolio =  pd.concat(portfolio.get()).sort_index()
		portfolio = portfolio.groupby('code').shift(periods = delay)

		return portfolio

	def reach_limit(self, start_date, end_date, univ):
		lmt = loader_other_info('lmt', start_date, end_date)
		df = loader_1min_daily('1min', start_date, end_date, ['close'])
		df /= 10000
		df = df.merge(lmt, on = ['date', 'code'], how = 'left').set_index('code', append = True)
		df = filter_univ(df, univ, start_date, end_date)
		# df['close_at_limit'] = (df['close'] == df['up_limit']) | (df['close'] == df['down_limit'])
		# df['close_at_limit'] = (df['close'] == df['up_limit']) | (df['close'] == df['down_limit'])
		df['close_at_limit'] = 0
		df.loc[df['close'] == df['up_limit'], 'close_at_limit'] = 1
		df.loc[df['close'] == df['down_limit'], 'close_at_limit'] = -1

		return df[['close_at_limit']]

	def daily_return_calc(self, start_date, end_date, univ_name):
		price_df = loader_1min_daily('1min', start_date, end_date, ['pre_close', 'close'])
		price_df = filter_univ(price_df, univ_name, start_date, end_date)

		# price_df['return'] = price_df.groupby('code')['close'].pct_change()
		# price_df['return'] = price_df['adj_close'].unstack().pct_change().stack()
		price_df['return'] = price_df['close'] / price_df['pre_close'] - 1

		return price_df[['return']]

	def IC_calc(self, scores, returns, shift, method):
		scores = scores.stack().rename('score').to_frame().groupby('code').shift(shift)
		returns  = returns.stack().rename('return').to_frame()

		merged = scores.merge(returns, on = ['date', 'code'], how = 'inner')

		ic = merged.groupby('date').apply(lambda x : x.corr(method = method).iloc[0,1])
		ic = ic.rename('ic').to_frame()
		# ic = prev_portfolio.corrwith(returns, axis = 1)

		# date = prev_portfolio.index[0]
		# return_df = pd.DataFrame({'ic': ic}, index = [date])
		# return_df.index.name = 'date'

		return ic

	def update_portfolio(self, prev_portfolio, reach_limit, update_portfolio):

		# align code columns
		update_portfolio, prev_portfolio = update_portfolio.align(prev_portfolio, join='outer', axis=1, fill_value=0)
		reach_limit, prev_portfolio = reach_limit.align(prev_portfolio, join = 'outer', axis=1, fill_value = 0)

		freeze_mask = ((reach_limit == 1) & (update_portfolio > prev_portfolio)) | \
					  ((reach_limit == -1) & (update_portfolio < prev_portfolio))

		update_portfolio = update_portfolio.mask(freeze_mask, prev_portfolio)

		return update_portfolio

	def drawdown_calc(self, return_series):

		df = return_series.rename('Cum Return').to_frame()
		df['max_to_date'] = df['Cum Return'].cummax()

		df['drawdown'] = (df['Cum Return'] - df['max_to_date'])
		df['max_drawdown'] = df['drawdown'].cummin()

		df['is_drawdown'] = df['drawdown'] < 0
		df['drawdown_duration'] = df['is_drawdown'].groupby((df['is_drawdown'] \
								!= df['is_drawdown'].shift()).cumsum()).cumsum()

		print(f"Max Drawdown is {df['max_drawdown'].iloc[-1]}.")
		print(f"Longest drawdown duration is {df['drawdown_duration'].max()}.")

		return df[['drawdown', 'max_drawdown', 'drawdown_duration']]

	def mean_daily_return_calc(self, return_df):
		return return_df[['return']].mean().iloc[0]
	def annualized_return_calc(self, return_series, method = 'add'):
		days = len(return_series)

		if method == 'add':
			annualized_return = return_series[-1] / days * 256

		if method == 'compound':
			annualized_return = (1 + return_series[-1]) ** (252 / days) - 1

		return annualized_return

	def annualized_risk_calc(self, return_series):
		return return_series.std() * (252 ** 0.5)

	def sharpe_ratio_calc(self, annual_returns, return_series, risk_free_rate = 0):
		# annual_returns = self.annualized_return_calc(return_series)
		annual_std = return_series.std() * (252 ** 0.5)
		sharpe_ratio = (annual_returns - risk_free_rate) / annual_std

		return sharpe_ratio





































	