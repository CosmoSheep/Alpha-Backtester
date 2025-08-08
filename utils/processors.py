import numpy as np
import pandas as pd
from zipfile import ZipFile
import os
from multiprocessing import Pool

from .path_manager import *
from .tools import *



def batch_process(key, date_list):
	start_date = min(date_list)
	end_date = max(date_list)

	processed_path = data_processor_map['qishi_data'][key]['processed_path']

	pkl_file_name = os.path.join(processed_path, \
					start_date.strftime('%Y%m%d') + '_to_' + end_date.strftime('%Y%m%d') + '.pkl')

	processor = globals().get(data_processor_map['qishi_data'][key]['data_processor'], None)

	# df = pd.DataFrame()
	tasks = ((date,) for date in date_list)
	with Pool() as pool:
		df = pool.starmap_async(processor, tasks)
		df.wait()

	df = df.get()
	df = pd.concat(df)

	directory = os.path.dirname(pkl_file_name)
	if not os.path.exists(directory):
		os.makedirs(directory)

	save_pkl_file(pkl_file_name, df)
	return df



def processor_raw_1min(date):
	date = date.strftime('%Y%m%d')
	processed_path = data_processor_map['qishi_data']['1min']['processed_path']
	processed_file = os.path.join(processed_path, date + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:
		print(f'Processing {date} 1min data')

		raw_file_path = os.path.join(data_processor_map['qishi_data']['1min']['raw_path'], date + '.zip')
		if not os.path.exists(raw_file_path):
			raise FileNotFoundError(f"file {raw_file_path} not found")
		else:
			df = pd.DataFrame()
			with ZipFile(raw_file_path, 'r') as zip_files:
				for file_name in zip_files.namelist():
					with zip_files.open(file_name) as file:
						cur_df = pd.read_csv(file, parse_dates=['date'])
						fill_0_index = (cur_df.drop(columns=['pre_close'])==0).all(axis=1)
						cur_df.loc[fill_0_index, ['open', 'high', 'low', 'close']] = cur_df.loc[fill_0_index, 'pre_close']

					df = pd.concat([df, cur_df], ignore_index=True)

			df['time'] = pd.to_datetime(df['time'].apply(lambda x: f"{x:04d}"), format='%H%M').dt.time
			# df = df.set_index(['date', 'code']).sort_index()
			# df = df.reset_index().groupby('code').agg({'date': 'first', 'pre_close': 'first','open': 'first', \
			# 	'high': 'max', 'low': 'min', 'close': 'last', 'volume': 'last', 'accturover': 'last'})
			# df = df.reset_index().set_index(['date', 'code'])

		# output_path = data_processor_map['qishi_data']['1min']['processed_path']
		# output_file = os.path.join(output_path, date + '.pkl')
		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)
	return df

def processor_raw_1min_agg(date):
	date  = date.strftime('%Y%m%d')
	processed_path = data_processor_map['qishi_data']['1min_agg']['processed_path']
	processed_file = os.path.join(processed_path, date + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:
		print(f'Processing aggregate {date} 1min data')
		raw_file_path = os.path.join(data_processor_map['qishi_data']['1min']['raw_path'], date + '.zip')
		if not os.path.exists(raw_file_path):
			raise FileNotFoundError(f"file {raw_file_path} not found")
		else:
			df = pd.DataFrame()
			with ZipFile(raw_file_path, 'r') as zip_files:
				for file_name in zip_files.namelist():
					with zip_files.open(file_name) as file:
						cur_df = pd.read_csv(file, parse_dates=['date'])
						fill_0_index = (cur_df.drop(columns=['pre_close'])==0).all(axis=1)
						cur_df.loc[fill_0_index, ['open', 'high', 'low', 'close']] = cur_df.loc[fill_0_index, 'pre_close']

					df = pd.concat([df, cur_df], ignore_index=True)

			# df['time'] = pd.to_datetime(df['time'].apply(lambda x: f"{x:04d}"), format='%H%M').dt.time
			# df = df.set_index(['date', 'code']).sort_index()
			df = df.reset_index().groupby('code').agg({'date': 'first', 'pre_close': 'first','open': 'first', \
				'high': 'max', 'low': 'min', 'close': 'last', 'volume': 'sum', 'turover': 'sum'})
			df = df.reset_index().set_index(['date', 'code'])
			df['vwap'] = (df['turover'] / df['volume'] * 10000).astype(int)

		# output_path = data_processor_map['qishi_data']['1min_agg']['processed_path']
		# output_file = os.path.join(output_path, date + '.pkl')
		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)
	return df


def processor_raw_adj_fct(date):
	date = date.strftime('%Y%m%d')
	processed_path = data_processor_map['qishi_data']['adj_fct']['processed_path']
	processed_file = os.path.join(processed_path, date + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:
		print(f'Processing {date} adj_fct data')
		year = date[:4]
		raw_file_path = os.path.join(data_processor_map['qishi_data']['adj_fct']['raw_path'], year, date + '.csv')
		if not os.path.exists(raw_file_path):
			raise FileNotFoundError(f"file {raw_file_path} not found")
		df = pd.read_csv(raw_file_path)
		df['date'] = pd.Timestamp(date)
		df = df.set_index('date')

		# output_path = data_processor_map['qishi_data']['adj_fct']['processed_path']
		# output_file = os.path.join(output_path, date + '.pkl')

		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)

	return df

def processor_raw_mkt(date):
	date = date.strftime('%Y%m%d')
	processed_path = data_processor_map['qishi_data']['mkt_val']['processed_path']
	processed_file = os.path.join(processed_path, date + '.pkl')

	try:
		df = load_pkl_file(processed_file)

	except:
		print(f'Processing {date} mkt_val data')
		year = date[:4]
		raw_file_path = os.path.join(data_processor_map['qishi_data']['mkt_val']['raw_path'], year, date + '.csv')


		if not os.path.exists(raw_file_path):
			raise FileNotFoundError(f"file {raw_file_path} not found")
		else:
			df = pd.read_csv(raw_file_path, parse_dates=['date'])
			df = df.set_index('date')

		# output_path = data_processor_map['qishi_data']['mkt_val']['processed_path']
		# output_file = os.path.join(output_path, date + '.pkl')
		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)
	return df


def processor_raw_lmt(date):
	date = date.strftime('%Y%m%d')
	processed_path = data_processor_map['qishi_data']['lmt']['processed_path']
	processed_file = os.path.join(processed_path, date + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:

		print(f'Processing {date} lmt data')
		year = date[:4]
		raw_file_path = os.path.join(data_processor_map['qishi_data']['lmt']['raw_path'], year, date + '.csv')


		if not os.path.exists(raw_file_path):
			raise FileNotFoundError(f"file {raw_file_path} not found")
		else:
			df = pd.read_csv(raw_file_path)
			df['date'] = pd.Timestamp(date)
			df = df.set_index('date')

		# output_path = data_processor_map['qishi_data']['lmt']['processed_path']
		# output_file = os.path.join(output_path, date + '.pkl')
		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)
	return df

def processor_raw_sw(date):
	date = date.strftime('%Y%m%d')
	processed_path = data_processor_map['qishi_data']['sw']['processed_path']
	processed_file = os.path.join(processed_path, date + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:
		print(f'Processing {date} sw data')
		year = date[:4]
		raw_file_path = os.path.join(data_processor_map['qishi_data']['sw']['raw_path'], year, date + '.csv')


		if not os.path.exists(raw_file_path):
			raise FileNotFoundError(f"file {raw_file_path} not found")
		else:
			df = pd.read_csv(raw_file_path)
			df['date'] = pd.Timestamp(date)
			df = df.set_index('date')

		# output_path = data_processor_map['qishi_data']['sw']['processed_path']
		# output_file = os.path.join(output_path, date + '.pkl')
		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)
	return df

def processor_raw_idx(date):
	date = date.strftime('%Y%m%d')
	processed_path = data_processor_map['qishi_data']['idx']['processed_path']
	processed_file = os.path.join(processed_path, date + '.pkl')

	if os.path.exists(processed_file):
		df = load_pkl_file(processed_file)
		return df

	print(f'Processing {date} idx data')
	year = date[:4]
	raw_file_path = os.path.join(data_processor_map['qishi_data']['idx']['raw_path'], year, date + '.csv')
	

	if not os.path.exists(raw_file_path):
		raise FileNotFoundError(f"file {raw_file_path} not found")
	else:
		df = pd.read_csv(raw_file_path, parse_dates=['date'])
		df = df.set_index('date')

	# output_path = data_processor_map['qishi_data']['idx']['processed_path']
	# output_file = os.path.join(output_path, date + '.pkl')
	directory = os.path.dirname(processed_file)
	if not os.path.exists(directory):
		os.makedirs(directory)

	save_pkl_file(processed_file, df)
	return df

def processor_raw_univ(date):
	date = date.strftime('%Y%m%d')
	processed_path = data_processor_map['qishi_data']['univ']['processed_path']
	processed_file = os.path.join(processed_path, date + '.pkl')

	if os.path.exists(processed_file):
		df = load_pkl_file(processed_file)
		return df

	print(f'Processing {date} univ data')
	year = date[:4]
	raw_file_path = data_processor_map['qishi_data']['univ']['raw_path']

	idx = ['hs300' ,'zz500', 'zz800', 'zz1000', 'zz9999']
	df = pd.DataFrame()

	for i in idx:
		file_path = os.path.join(raw_file_path, i, year, date+'.csv')
		if not os.path.exists(raw_file_path):
			raise FileNotFoundError(f"file {file_path} not found")
		else:
			univ = pd.read_csv(file_path)
			univ['date'] = pd.Timestamp(date)
			univ[i] = 1
			if df.empty:
				df = univ
			else:
				df = df.merge(univ, on=['date', 'code', 'name'], how='outer')

	df = df.fillna(0)
	df = df.set_index('date')

	# output_path = data_processor_map['qishi_data']['univ']['processed_path']
	# output_file = os.path.join(output_path, date + '.pkl')
	directory = os.path.dirname(processed_file)
	if not os.path.exists(directory):
		os.makedirs(directory)

	save_pkl_file(processed_file, df)
	return df
		

def process_raw_lst_date():
	processed_path = data_processor_map['qishi_data']['lst_date']['processed_path']
	processed_file = os.path.join(processed_path, 'lst_date.pkl')

	if os.path.exists(processed_file):
		df = load_pkl_file(processed_file)
		return df

	print(f'Processing lst data')
	raw_file_path = data_processor_map['qishi_data']['lst_date']['raw_path']

	if not os.path.exists(raw_file_path):
		raise FileNotFoundError(f"file {file_path} not found")
	else:
		df = pd.read_csv(raw_file_path, parse_dates=['lst_date','delst_date'])

	# output_path = data_processor_map['qishi_data']['lst_date']['processed_path']
	# output_file = os.path.join(output_path, 'lst_date.pkl')
	directory = os.path.dirname(processed_file)
	if not os.path.exists(directory):
		os.makedirs(directory)

	save_pkl_file(processed_file, df)
	return df


def processor_raw_halt_date():
	processed_path = data_processor_map['qishi_data']['halt_date']['processed_path']
	processed_file = os.path.join(processed_path, 'halt_date.pkl')

	if os.path.exists(processed_file):
		df = load_pkl_file(processed_file)
		return df

	print(f'Processing halt_date data')
	raw_file_path = data_processor_map['qishi_data']['halt_date']['raw_path']

	if not os.path.exists(raw_file_path):
		raise FileNotFoundError(f"file {file_path} not found")
	else:
		df = pd.read_csv(raw_file_path, parse_dates=['halt_date', 'restart_date'])

		df['halt_time'] = pd.to_datetime(df['halt_time'].apply(lambda x: f"{x:06d}"), format='%H%M%S').dt.time
		df['restart_time'] = pd.to_datetime(df['restart_time'].apply(lambda x: f"{x:06d}"), format='%H%M%S').dt.time
		df = df.set_index('halt_date')

	# output_path = data_processor_map['qishi_data']['halt_date']['processed_path']
	# output_file = os.path.join(output_path, 'halt_date.pkl')
	directory = os.path.dirname(processed_file)
	if not os.path.exists(directory):
		os.makedirs(directory)

	save_pkl_file(processed_file, df)
	return df


def processor_raw_st_date():
	processed_path = data_processor_map['qishi_data']['st_date']['processed_path']
	processed_file = os.path.join(processed_path, 'st_date.pkl')

	if os.path.exists(processed_file):
		df = load_pkl_file(processed_file)
		return df

	print(f'Processing st_date data')
	raw_file_path = data_processor_map['qishi_data']['st_date']['raw_path']

	if not os.path.exists(raw_file_path):
		raise FileNotFoundError(f"file {raw_file_path} not found")
	else:
		df = pd.read_csv(raw_file_path, parse_dates=['eff_date'])

		df['eff_time'] = pd.to_datetime(df['eff_time'].apply(lambda x: f"{x:06d}"), format='%H%M%S').dt.time
		df = df.set_index(['eff_date', 'code'])

	# output_path = data_processor_map['qishi_data']['st_date']['processed_path']
	# output_file = os.path.join(output_path, 'halt_date.pkl')
	directory = os.path.dirname(processed_file)
	if not os.path.exists(directory):
		os.makedirs(directory)

	save_pkl_file(processed_file, df)
	return df

def processor_raw_trd_date():
	processed_path = data_processor_map['qishi_data']['trd_date']['processed_path']
	processed_file = os.path.join(processed_path, 'trd_date.pkl')

	if os.path.exists(processed_file):
		df = load_pkl_file(processed_file)
		return df

	print(f'Processing trd_date data')
	raw_file_path = data_processor_map['qishi_data']['trd_date']['raw_path']

	if not os.path.exists(raw_file_path):
		raise FileNotFoundError(f"file {raw_file_path} not found")
	else:
		df = pd.read_csv(raw_file_path, parse_dates=['date']) 
		df = df.set_index('date')

	# output_path = data_processor_map['qishi_data']['trd_date']['processed_path']

	# if not os.path.exists(output_path):
	# 	raise FileNotFoundError(f"directory {output_path} not found")

	# output_file = os.path.join(output_path, 'trd_date.pkl')
	directory = os.path.dirname(processed_file)
	if not os.path.exists(directory):
		os.makedirs(directory)

	save_pkl_file(processed_file, df)
	return df

def processor_intraday_liq(date):

	processed_itd_liq_path = data_processor_map['qishi_data']['intraday_liq']['processed_path']
	processed_itd_liq_file = os.path.join(processed_itd_liq_path, date.strftime('%Y%m%d') + '.pkl')

	try:
		liq_df = load_pkl_file(processed_itd_liq_file)
	except:
		print(f'Processing {date} intraday liquidity data')

		df = processor_raw_1min(date)
		df = df.set_index(['date', 'time', 'code'])

		liq_df = pd.DataFrame([], index=df.index)
		df['return'] = df[['close']].unstack('code').pct_change().stack()

		ret = df['return'].unstack()
		vol = df['volume'].unstack()
		turover = df['turover'].unstack()

		liq_df['buy_vol'] = vol[ret>0].fillna(0).stack()
		liq_df['sell_vol'] = vol[ret<0].fillna(0).stack()
		liq_df['buy_turover'] = turover[ret>0].fillna(0).stack()
		liq_df['sell_turover'] = turover[ret<0].fillna(0).stack()

		liq_df['item_volume'] = (df['volume'] / df['dif_mi'])
		liq_df['return'] = df['return']
		liq_df['close'] = df['close']
		liq_df['match_items'] = df['match_items']
		liq_df['dif_mi'] = df['dif_mi']
		liq_df['volume'] = df['volume']

		directory = os.path.dirname(processed_itd_liq_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_itd_liq_file, liq_df)

	return liq_df

def processor_agg_liq(date):
	processed_liq_agg_path = data_processor_map['qishi_data']['liq_agg']['processed_path']
	processed_liq_agg_file = os.path.join(processed_liq_agg_path, date.strftime('%Y%m%d') + '.pkl')

	try:
		df = load_pkl_file(processed_liq_agg_file)
	except:
		print(f'Processing {date} aggregated liquidity data')

		itd_df = processor_intraday_liq(date)

		df = pd.DataFrame([], index = itd_df.reset_index(['time']).index.unique())
		df = df.reset_index('date')
		df['buy_vol'] = itd_df.unstack()['buy_vol'].sum(axis = 0).astype(int)
		df['sell_vol'] = itd_df.unstack()['sell_vol'].sum(axis = 0).astype(int)
		df['buy_turover'] = itd_df.unstack()['buy_turover'].sum(axis = 0)
		df['sell_turover'] = itd_df.unstack()['sell_turover'].sum(axis = 0)

		df = df.set_index('date', append=True).swaplevel()
		directory = os.path.dirname(processed_liq_agg_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_liq_agg_file, df)

	return df

def processor_order_vol(date, window=5):
	processed_order_vol_path = data_processor_map['qishi_data']['order_vol']['processed_path']
	processed_order_vol_file = os.path.join(processed_order_vol_path, str(window) + 'day_window', date.strftime('%Y%m%d') + '.pkl')

	try:
		df = load_pkl_file(processed_order_vol_file)
	except:
		print(f'Processing {date} order volume data')

		df = processor_intraday_liq(date)

		trd_path = data_processor_map['qishi_data']['trd_date']['processed_path']
		trd_file = os.path.join(trd_path, 'trd_date.pkl')
		trd_date = load_pkl_file(trd_file)
		trd_date = list(trd_date[trd_date['is_open']==1].index)

		past_date = date
		cnt = window
		while cnt > 0:
			past_date = past_date - pd.Timedelta('1D')
			if past_date in trd_date:
				backwards_df = processor_intraday_liq(past_date)
				df = pd.concat([backwards_df, df])
				cnt -= 1


		min_window = window * 240 + 1
		pivot_df = df['item_volume'].unstack()
		percentile_25 = pivot_df.rolling(min_window).quantile(0.25)
		percentile_75 = pivot_df.rolling(min_window).quantile(0.75)

		large_mask = (pivot_df > percentile_75)
		small_mask = (pivot_df < percentile_25)
		medium_mask = (percentile_25 <= pivot_df) & (pivot_df <= percentile_75)

		buy_mask = df['return'].unstack() > 0
		sell_mask = df['return'].unstack() < 0

		vol = df['volume'].unstack()

		df['medium_buy'] = vol[medium_mask & buy_mask].stack()
		df['medium_sell'] = vol[medium_mask & sell_mask].stack()
		df['large_buy'] = vol[large_mask & buy_mask].stack()
		df['large_sell'] = vol[large_mask & sell_mask].stack()
		df['small_buy'] = vol[small_mask & buy_mask].stack()
		df['small_sell'] = vol[small_mask & sell_mask].stack()

		df = df.query(f'date == {date.strftime("%Y%m%d")}').fillna(0)\
				[['large_buy', 'large_sell', 'small_buy', \
				  'small_sell', 'medium_buy', 'medium_sell']]

		directory = os.path.dirname(processed_order_vol_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_order_vol_file, df)

	return df

def processor_order_vol_agg(date):
	processed_ov_path = data_processor_map['qishi_data']['order_vol_agg']['processed_path']
	processed_ov_file = os.path.join(processed_ov_path, date.strftime('%Y%m%d') + '.pkl')

	try:
		df = load_pkl_file(processed_ov_file)
	except:
		print(f'Processing {date} aggregated liquidity data')

		df_1min = processor_order_vol(date)

		df = pd.DataFrame([], index = df_1min.reset_index(['time']).index.unique())
		df = df.reset_index('date')
		pivot_df = df_1min.unstack()

		df['large_buy'] = pivot_df['large_buy'].sum(axis = 0).astype(int)
		df['large_sell'] = pivot_df['large_sell'].sum(axis = 0).astype(int)
		df['medium_buy'] = pivot_df['medium_buy'].sum(axis = 0).astype(int)
		df['medium_sell'] = pivot_df['medium_sell'].sum(axis = 0).astype(int)
		df['small_buy'] = pivot_df['small_buy'].sum(axis = 0).astype(int)
		df['small_sell'] = pivot_df['small_sell'].sum(axis = 0).astype(int)

		df = df.set_index('date', append=True).swaplevel().sort_index()
		directory = os.path.dirname(processed_ov_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_ov_file, df)

	return df

def processor_1min_wap(date):
	processed_path = data_processor_map['qishi_data']['1min_wap']['processed_path']
	processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:
		print(f'Processing {date} 1min wap data')

		df_1min = processor_raw_1min(date)

		# fill zero values by pre_close
		zero_index = df_1min.query('open == 0').index
		for field in ['open','high', 'low', 'close']:
			df_1min.loc[zero_index, field] = df_1min.loc[zero_index]['pre_close']

		df = pd.DataFrame([], index = df_1min.set_index(['date', 'code']).index.unique())

		pivot_df = df_1min.set_index(['date','time', 'code'])[['open', 'close', 'high', 'low','volume']].unstack()

		twap = (((pivot_df['high'] + pivot_df['low']) / 2).sum()\
				/(60 * 4)).rename('twap').reset_index()

		vwap = ((pivot_df['close'] * pivot_df['volume']).sum()\
			   / pivot_df['volume'].sum())\
				.rename('vwap').reset_index()

		low = pivot_df['low'].min()\
				.rename('low').reset_index()

		high = pivot_df['high'].max()\
				.rename('high').reset_index()

		open = pivot_df['open'].iloc[0]\
				.rename('open').reset_index()

		close = pivot_df['close'].iloc[-1]\
				.rename('close').reset_index()

		df = (df.reset_index()\
			   .merge(twap, on = 'code', how = 'left')\
			   .merge(vwap, on = 'code', how = 'left')\
			   .merge(low, on = 'code', how = 'left')\
			   .merge(high, on = 'code', how = 'left')\
			   .merge(open, on = 'code', how = 'left')\
			   .merge(close, on = 'code', how = 'left'))

		df = df.set_index(['date', 'code'])
		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)

	return df

def processor_com(date):
	processed_path = data_processor_map['qishi_data']['com']['processed_path']
	processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:
		print(f'Processing {date} com data')
		df_1min = processor_raw_1min(date)
		df_1min = df_1min.set_index(['date', 'time'])

		k_num = pd.DataFrame({'k_num' : np.arange(1,241, 1)}, index = df_1min.index.unique())
		df_1min = df_1min.merge(k_num, on = ['date', 'time'], how = 'left')

		df_1min = df_1min.set_index(['code'], append = True)
		df_1min['return'] = df_1min['close'] / df_1min['open'] - 1

		up = df_1min['return'].unstack() > 0
		down = df_1min['return'].unstack() < 0

		df = pd.DataFrame([], index = df_1min.reset_index()\
						  	  .set_index(['date', 'code']).index.unique()).reset_index()

		Gu = ((df_1min['return'].unstack() * df_1min['k_num'].unstack() * up).sum() \
			 / (df_1min['return'].unstack() * up).sum())\
			  .rename('Gu').to_frame()

		Gd = ((df_1min['return'].unstack() * df_1min['k_num'].unstack() * down).sum() \
			 / (df_1min['return'].unstack() * down).sum())\
			.rename('Gd').to_frame()

		df = df.merge(Gu, on = 'code', how = 'inner')\
			   .merge(Gd, on = 'code', how = 'inner')\
			   .set_index(['date', 'code']).sort_index()

		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)

	return df



def processor_wt_com(date):
	processed_path = data_processor_map['qishi_data']['wt_com']['processed_path']
	processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:
		print(f'Processing {date} com_wt data')
		df_1min = processor_raw_1min(date)
		df_1min = df_1min.set_index(['date', 'time'])

		k_num = (np.linspace(0, 2, 240, endpoint=True) - 1) ** 2 + 1
		k_num = pd.DataFrame({'k_num' : k_num}, index = df_1min.index.unique())

		# k_num = pd.DataFrame({'k_num' : np.arange(1,241, 1)}, index = df_1min.index.unique())
		df_1min = df_1min.merge(k_num, on = ['date', 'time'], how = 'left')

		df_1min = df_1min.set_index(['code'], append = True)
		df_1min['return'] = df_1min['close'] / df_1min['open'] - 1

		up = df_1min['return'].unstack() > 0
		down = df_1min['return'].unstack() < 0

		df = pd.DataFrame([], index = df_1min.reset_index()\
						  	  .set_index(['date', 'code']).index.unique()).reset_index()

		Gu = ((df_1min['return'].unstack() * df_1min['k_num'].unstack() * up).sum() \
			 / (df_1min['return'].unstack() * up).sum())\
			  .rename('Gu').to_frame()

		Gd = ((df_1min['return'].unstack() * df_1min['k_num'].unstack() * down).sum() \
			 / (df_1min['return'].unstack() * down).sum())\
			.rename('Gd').to_frame()

		df = df.merge(Gu, on = 'code', how = 'inner')\
			   .merge(Gd, on = 'code', how = 'inner')\
			   .set_index(['date', 'code']).sort_index()

		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)

	return df

def processor_buy_sell(date):
	processed_path = data_processor_map['qishi_data']['buy_sell']['processed_path']
	processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

	try:
		df = load_pkl_file(processed_file)
	except:
		print(f'Processing {date} buy sell data')
		df_liq = processor_intraday_liq(date)

		up = df_liq['close'].unstack() > df_liq['close'].unstack().iloc[-1]
		down = df_liq['close'].unstack() < df_liq['close'].unstack().iloc[-1]

		total_turover = (df_liq['buy_turover'] + df_liq['sell_turover']).unstack().sum()
		turover_buy_up = (df_liq['buy_turover'].unstack() * up).sum() / total_turover
		turover_buy_down = (df_liq['buy_turover'].unstack() * down).sum() / total_turover
		turover_sell_up = (df_liq['sell_turover'].unstack() * up).sum() / total_turover
		turover_sell_down = (df_liq['sell_turover'].unstack() * down).sum() / total_turover

		total_vol = (df_liq['buy_vol'] + df_liq['sell_vol']).unstack().sum()
		vol_buy_up = (df_liq['buy_vol'].unstack() * up).sum() / total_vol
		vol_buy_down = (df_liq['buy_vol'].unstack() * down).sum() / total_vol
		vol_sell_up = (df_liq['sell_vol'].unstack() * up).sum() / total_vol
		vol_sell_down = (df_liq['sell_vol'].unstack() * down).sum() / total_vol

		df = pd.DataFrame({}, index = df_liq.reset_index('time').index.unique())

		df = (df.reset_index()\
			  	.merge(total_turover.rename('total_turover').to_frame(), on = 'code', how = 'left')\
				.merge(turover_buy_up.rename('turover_buy_up').to_frame(), on = 'code', how = 'left')\
				.merge(turover_buy_down.rename('turover_buy_down').to_frame(), on = 'code', how = 'left')\
				.merge(turover_sell_up.rename('turover_sell_up').to_frame(), on = 'code', how = 'left')\
				.merge(turover_sell_down.rename('turover_sell_down').to_frame(), on = 'code', how = 'left')\
				.merge(total_vol.rename('total_vol').to_frame(), on = 'code', how = 'left')\
				.merge(vol_buy_up.rename('vol_buy_up').to_frame(), on = 'code', how = 'left')\
				.merge(vol_buy_down.rename('vol_buy_down').to_frame(), on = 'code', how = 'left')\
				.merge(vol_sell_up.rename('vol_sell_up').to_frame(), on = 'code', how = 'left')\
				.merge(vol_sell_down.rename('vol_sell_down').to_frame(), on = 'code', how = 'left'))\
				.set_index(['date', 'code'])

		directory = os.path.dirname(processed_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		save_pkl_file(processed_file, df)

	return df
