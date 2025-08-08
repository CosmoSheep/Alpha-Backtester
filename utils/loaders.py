import os
import pandas as pd
from .processors import *
from .path_manager import *
from .tools import *
from functools import lru_cache


# load lst_date, halt_date, st_date, trd_date
def loader_date_info(key, fields = slice(None)):
	print(f'Loading {key} data...')
	processed_path = data_processor_map['qishi_data'][key]['processed_path']
	processed_file = os.path.join(processed_path, key + '.pkl')

	if not os.path.exists(processed_file):
		processor = globals().get(data_processor_map['qishi_data'][key]['data_processor'], None)
		df = processor()
	else:
		df = load_pkl_file(processed_file)

	return df[fields]

def get_open_dates():
	print('Getting open dates...')

	trd_date = loader_date_info('trd_date', ['is_open']).set_index('is_open', append=True)

	open_date = trd_date.loc[(slice(None),1), :].index.get_level_values('date')
	open_date = pd.to_datetime(open_date.astype(str), format='%Y-%m-%d')

	return open_date

open_date = get_open_dates()

def get_available_dates(start_date, end_date):
	date_range = pd.date_range(start=start_date, end=end_date)
	availabel_dates = (date_range & open_date)

	return availabel_dates


# load adj_fct, mkt_val, lmt, sw, idx, univ
def loader_other_info(key, start_date, end_date, fields=slice(None)):
	print(f'Loading {key} data from {start_date} to {end_date}...')
	availabel_dates = get_available_dates(start_date, end_date)
	eff_start_date = min(availabel_dates)
	eff_end_date = max(availabel_dates)

	processed_path = data_processor_map['qishi_data'][key]['processed_path']

	pkl_file_name = os.path.join(processed_path, \
								 eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')

	if not os.path.exists(pkl_file_name):
		df = batch_process(key, availabel_dates)

	else:
		df = load_pkl_file(pkl_file_name)

	return df[fields]


def loader_other_info_window(key, date, window, fields=slice(None)):
	print(f'Loading {key} {window} days data up to {date}...')
	if len(open_date) >= window:
		selected_dates = open_date[open_date <= date][-window:]
	else:
		print('Window larger than available data periods')
		return

	df = pd.DataFrame()

	for date in selected_dates:

		processed_path = data_processor_map['qishi_data'][key]['processed_path']
		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')
		processor = getattr(globals(), data_processor_map['qishi_data'][key]['data_processor'], None)

		if not os.path.exists(processed_file):
			tb = processor(date.strftime('%Y%m%d'))
		else:
			tb = load_pkl_file(processed_file)

		df = pd.concat([df, tb[fields]])

	return df


def loader_1min_daily(key, start_date, end_date, fields = slice(None), adjust = True):
	print(f'Loading 1min daily data from {start_date} to {end_date}...')
	availabel_dates = get_available_dates(start_date, end_date)
	eff_start_date = min(availabel_dates)
	eff_end_date = max(availabel_dates)

	processed_path = data_processor_map['qishi_data']['1min_agg']['processed_path']

	pkl_file_name = os.path.join(processed_path, \
					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')

	if not os.path.exists(pkl_file_name):
		df = batch_process('1min_agg', availabel_dates)
	else:
		df = load_pkl_file(pkl_file_name)


	df = df[fields]

	if adjust:
		adj_fct = loader_other_info('adj_fct', start_date, end_date)
		adj_fields = set(['open', 'close', 'high', 'low', 'vwap']) & set(df.columns.to_list())
		for field in adj_fields:
			df[f'adj_{field}'] = adjust_dynamic(df[field], adj_fct, 'price')
		if 'volume' in df.columns.to_list():
			df[f'adj_volume'] = adjust_dynamic(df['volume'], adj_fct, 'volume')

	return df

def loader_1min_daily_window(key, date, window, fields = slice(None), adjust = True):
	print(f'Loading {window} days 1min data up to {date}...')
	if len(open_date) >= window:
		selected_dates = open_date[open_date <= date][-window:]
	else:
		print('Window larger than available data periods')
		return

	df = pd.DataFrame()

	for date in selected_dates:

		processed_path = data_processor_map['qishi_data']['1min_agg']['processed_path']
		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

		if not os.path.exists(processed_file):
			tb = processor_raw_1min(date.strftime('%Y%m%d'))

		else:
			tb = load_pkl_file(processed_file)
		
		df = pd.concat([df, tb[fields]])

	if adjust:
		adj_fct = loader_other_info('adj_fct', start_date, end_date)
		adj_fields = set(['open', 'close', 'high', 'low']) & set(df.columns.to_list())
		for field in adj_fields:
			df[f'adj_{field}'] = adjust_dynamic(df[field], adj_fct, 'price')
		if 'volume' in df.columns.to_list():
			df[f'adj_volume'] = adjust_dynamic(df['volume'], adj_fct, 'volume')

	return df

@lru_cache
def loader_1min_single(key, date, univ_name, fields = slice(None)):
	processed_path = data_processor_map['qishi_data']['1min']['processed_path']

	pkl_file_name = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

	try:
		df = load_pkl_file(pkl_file_name)
		univ = loader_other_info_window('univ', date, 1)
		univ = univ.set_index(univ_name, append = True).query(f'{univ_name} == 1')
		df = df.merge(univ[['code']], on = ['date', 'code'], how = 'inner')

	except:
		print('1min data file not found')

	df = df[fields]

	return df

def loader_1min(key, start_date, end_date, fields = slice(None), adjust = True):
	print(f'Loading 1min daily data from {start_date} to {end_date}...')
	availabel_dates = get_available_dates(start_date, end_date)
	eff_start_date = min(availabel_dates)
	eff_end_date = max(availabel_dates)

	processed_path = data_processor_map['qishi_data']['1min']['processed_path']

	pkl_file_name = os.path.join(processed_path, \
					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')

	if not os.path.exists(pkl_file_name):
		df = batch_process('1min', availabel_dates)
	else:
		df = load_pkl_file(pkl_file_name)


	df = df[fields]

	if adjust:
		adj_fct = loader_other_info('adj_fct', start_date, end_date)
		adj_fields = set(['open', 'close', 'high', 'low']) & set(df.columns.to_list())
		for field in adj_fields:
			df[f'adj_{field}'] = adjust_dynamic_1min(df[field], adj_fct, 'price')
		if 'accvolume' in df.columns.to_list():
			df[f'adj_volume'] = adjust_dynamic_1min(df['volume'], adj_fct, 'volume')

	return df

def loader_1min_window(key, date, window, fields = slice(None), adjust = True):
	print(f'Loading {window} days 1min data up to {date}...')
	if len(open_date) >= window:
		selected_dates = open_date[open_date <= date][-window:]
	else:
		print('Window larger than available data periods')
		return

	df = pd.DataFrame()

	for date in selected_dates:

		processed_path = data_processor_map['qishi_data']['1min']['processed_path']
		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

		if not os.path.exists(processed_file):
			tb = processor_raw_1min(date.strftime('%Y%m%d'))

		else:
			tb = load_pkl_file(processed_file)

		df = pd.concat([df, tb[fields]])

	df = df.set_index(['date', 'time', 'code'])

	if adjust:
		adj_fct = loader_other_info_window('adj_fct', date, window)
		adj_fields = set(['open', 'close', 'high', 'low']) & set(df.columns.to_list())
		for field in adj_fields:
			df[f'adj_{field}'] = adjust_dynamic_1min(df[field], adj_fct, 'price')
		if 'volume' in df.columns.to_list():
			df[f'adj_volume'] = adjust_dynamic_1min(df['volume'], adj_fct, 'volume')

	return df

def loader_derived_data(key, start_date, end_date, fields = slice(None)):
	print(f'Loading {key} data from {start_date} to {end_date}...')
	availabel_dates = get_available_dates(start_date, end_date)
	eff_start_date = min(availabel_dates)
	eff_end_date = max(availabel_dates)

	processed_path = data_processor_map['qishi_data'][key]['processed_path']

	pkl_file_name = os.path.join(processed_path, \
					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')

	if not os.path.exists(pkl_file_name):
		df = batch_process(key, availabel_dates)
	else:
		df = load_pkl_file(pkl_file_name)

	df = df[fields]

	return df

def loader_alpha(alpha_path, start_date, end_date):
	print(f'Loading alpha data from {start_date} to {end_date}...')
	file_list = os.listdir(alpha_path)

	df = pd.DataFrame()
	for file_name in file_list:
		try:
			file = os.path.join(alpha_path, file_name)
			cur = load_pkl_file(file)
			df = pd.concat([df, cur])
		except:
			pass

		df = df.sort_index()

	return df




# def loader_intraday_liquidity(key, start_date, end_date, fields = slice(None)):
# 	print(f'Loading intraday liquidity data from {start_date} to {end_date}...')
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	eff_start_date = min(availabel_dates)
# 	eff_end_date = max(availabel_dates)
#
# 	processed_path = data_processor_map['qishi_data']['intraday_liq']['processed_path']
#
# 	pkl_file_name = os.path.join(processed_path, \
# 					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')
#
# 	if not os.path.exists(pkl_file_name):
# 		df = batch_process('intraday_liq', availabel_dates)
# 	else:
# 		df = load_pkl_file(pkl_file_name)
#
# 	df = df[fields]
#
# 	return df

def loader_intraday_liquidity_window(key, date, window, fields = slice(None)):
	print(f'Loading {window} days intraday liquidity data up to {date}...')
	if len(open_date) >= window:
		selected_dates = open_date[open_date <= date][-window:]
	else:
		print('Window larger than available data periods')
		return

	df = pd.DataFrame()

	for date in selected_dates:

		processed_path = data_processor_map['qishi_data']['intraday_liq']['processed_path']
		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

		if not os.path.exists(processed_file):
			tb = processor_intraday_liq(date)

		else:
			tb = load_pkl_file(processed_file)

		df = pd.concat([df, tb[fields]])

	df = df.sort_index()

	return df

# def loader_liquidity_agg(key, start_date, end_date, fields = slice(None)):
# 	print(f'Loading 1min daily data from {start_date} to {end_date}...')
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	eff_start_date = min(availabel_dates)
# 	eff_end_date = max(availabel_dates)
#
# 	processed_path = data_processor_map['qishi_data']['liq_agg']['processed_path']
#
# 	pkl_file_name = os.path.join(processed_path, \
# 					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')
#
# 	if not os.path.exists(pkl_file_name):
# 		df = batch_process('liq_agg', availabel_dates)
# 	else:
# 		df = load_pkl_file(pkl_file_name)
#
#
# 	df = df[fields]
#
# 	return df

# def loader_order_vol(key, start_date, end_date, fields = slice(None)):
# 	print(f'Loading 1min daily data from {start_date} to {end_date}...')
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	eff_start_date = min(availabel_dates)
# 	eff_end_date = max(availabel_dates)
#
# 	processed_path = data_processor_map['qishi_data']['order_vol']['processed_path']
#
# 	pkl_file_name = os.path.join(processed_path, \
# 					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')
#
# 	if not os.path.exists(pkl_file_name):
# 		df = batch_process('order_vol', availabel_dates)
# 	else:
# 		df = load_pkl_file(pkl_file_name)
#
#
# 	df = df[fields]
#
# 	return df

# def loader_order_vol_agg(key, start_date, end_date, fields = slice(None)):
# 	print(f'Loading 1min daily data from {start_date} to {end_date}...')
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	eff_start_date = min(availabel_dates)
# 	eff_end_date = max(availabel_dates)
#
# 	processed_path = data_processor_map['qishi_data']['order_vol_agg']['processed_path']
#
# 	pkl_file_name = os.path.join(processed_path, \
# 					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')
#
# 	if not os.path.exists(pkl_file_name):
# 		df = batch_process('order_vol_agg', availabel_dates)
# 	else:
# 		df = load_pkl_file(pkl_file_name)
#
#
# 	df = df[fields]
#
# 	return df

def loader_1min_wap(key, start_date, end_date, fields = slice(None), adjust = True):
	print(f'Loading 1min wap data from {start_date} to {end_date}...')
	availabel_dates = get_available_dates(start_date, end_date)
	eff_start_date = min(availabel_dates)
	eff_end_date = max(availabel_dates)

	processed_path = data_processor_map['qishi_data']['1min_wap']['processed_path']

	pkl_file_name = os.path.join(processed_path, \
					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')

	if not os.path.exists(pkl_file_name):
		df = batch_process('1min_wap', availabel_dates)
	else:
		df = load_pkl_file(pkl_file_name)

	df = df[fields]

	if adjust:
		adj_fct = loader_other_info('adj_fct', start_date, end_date)
		adj_fields = set(['open', 'close', 'high', 'low', 'twap', 'vwap']) & set(df.columns.to_list())
		for field in adj_fields:
			df[f'adj_{field}'] = adjust_dynamic(df[field], adj_fct, 'price')
		if 'volume' in df.columns.to_list():
			df[f'adj_volume'] = adjust_dynamic(df['volume'], adj_fct, 'volume')

	return df

def loader_1min_wap_window(key, date, window, fields = slice(None), adjust = True):
	print(f'Loading {window} days 1min data up to {date}...')
	if len(open_date) >= window:
		selected_dates = open_date[open_date <= date][-window:]
	else:
		print('Window larger than available data periods')
		return

	df = pd.DataFrame()

	for date in selected_dates:

		processed_path = data_processor_map['qishi_data']['1min_wap']['processed_path']
		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

		if not os.path.exists(processed_file):
			tb = processor_1min_wap(date.strftime('%Y%m%d'))

		else:
			tb = load_pkl_file(processed_file)

		df = pd.concat([df, tb[fields]])

	if adjust:
		adj_fct = loader_other_info('adj_fct', start_date, end_date)
		adj_fields = set(['open', 'close', 'high', 'low', 'twap', 'vwap']) & set(df.columns.to_list())
		for field in adj_fields:
			df[f'adj_{field}'] = adjust_dynamic(df[field], adj_fct, 'price')
		if 'volume' in df.columns.to_list():
			df[f'adj_volume'] = adjust_dynamic(df['volume'], adj_fct, 'volume')

	return df

	
# def loader_adj_fct(start_date, end_date, fields = slice(None)):
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	df = pd.DataFrame()

# 	for date in availabel_dates:

# 		processed_path = data_processor_map['qishi_data']['adj_fct']['processed_path']
# 		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

# 		if not os.path.exists(processed_file):
# 			processor_raw_adj_fct(date.strftime('%Y%m%d'))


# 		with open(processed_file, 'rb') as f:
# 			tb = pickle.load(f)

# 		df = pd.concat([df, tb[fields]])

# 	return df

# def loader_mkt(start_date, end_date, fields = slice(None)):
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	df = pd.DataFrame()

# 	for date in availabel_dates:

# 		processed_path = data_processor_map['qishi_data']['mkt_val']['processed_path']
# 		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

# 		if not os.path.exists(processed_file):
# 			processor_raw_mkt(date.strftime('%Y%m%d'))

# 		with open(processed_file, 'rb') as f:
# 			tb = pickle.load(f)

# 		df = pd.concat([df, tb[fields]])

# 	return df


# def loader_lmt(start_date, end_date, fields = slice(None)):
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	df = pd.DataFrame()

# 	for date in availabel_dates:

# 		processed_path = data_processor_map['qishi_data']['lmt']['processed_path']
# 		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

# 		if not os.path.exists(processed_file):
# 			processor_raw_lmt(date.strftime('%Y%m%d'))

# 		with open(processed_file, 'rb') as f:
# 			tb = pickle.load(f)

# 		df = pd.concat([df, tb[fields]])

# 	return df

# def loader_sw(start_date, end_date, fields = slice(None)):
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	df = pd.DataFrame()

# 	for date in availabel_dates:

# 		processed_path = data_processor_map['qishi_data']['sw']['processed_path']
# 		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

# 		if not os.path.exists(processed_file):
# 			processor_raw_sw(date.strftime('%Y%m%d'))

# 		with open(processed_file, 'rb') as f:
# 			tb = pickle.load(f)

# 		df = pd.concat([df, tb[fields]])

# 	return df

# def loader_idx(start_date, end_date, fields = slice(None)):
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	df = pd.DataFrame()

# 	for date in availabel_dates:

# 		processed_path = data_processor_map['qishi_data']['idx']['processed_path']
# 		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

# 		if not os.path.exists(processed_file):
# 			processor_raw_idx(date.strftime('%Y%m%d'))

# 		with open(processed_file, 'rb') as f:
# 			tb = pickle.load(f)

# 		df = pd.concat([df, tb[fields]])

# 	return df

# def loader_univ(start_date, end_date, fields = slice(None)):
# 	availabel_dates = get_available_dates(start_date, end_date)
# 	df = pd.DataFrame()

# 	for date in availabel_dates:

# 		processed_path = data_processor_map['qishi_data']['univ']['processed_path']
# 		processed_file = os.path.join(processed_path, date.strftime('%Y%m%d') + '.pkl')

# 		if not os.path.exists(processed_file):
# 			processor_raw_univ(date.strftime('%Y%m%d'))

# 		with open(processed_file, 'rb') as f:
# 			tb = pickle.load(f)

# 		df = pd.concat([df, tb[fields]])

# 	return df



# def loader_lst_date(fields = slice(None)):	
# 	processed_path = data_processor_map['qishi_data']['lst_date']['processed_path']
# 	processed_file = os.path.join(processed_path, 'lst_date.pkl')


# 	if not os.path.exists(processed_file):
# 		processor_raw_lst_date()

# 	with open(processed_file, 'rb') as f:
# 		df = pickle.load(f)

# 	return df[fields]

# def loader_halt_date(fields = slice(None)):	
# 	processed_path = data_processor_map['qishi_data']['halt_date']['processed_path']
# 	processed_file = os.path.join(processed_path, 'halt_date.pkl')


# 	if not os.path.exists(processed_file):
# 		processor_raw_halt_date()

# 	with open(processed_file, 'rb') as f:
# 		df = pickle.load(f)

# 	return df[fields]

# def loader_st_date(fields = slice(None)):	
# 	processed_path = data_processor_map['qishi_data']['st_date']['processed_path']
# 	processed_file = os.path.join(processed_path, 'st_date.pkl')


# 	if not os.path.exists(processed_file):
# 		processor_raw_st_date()

# 	with open(processed_file, 'rb') as f:
# 		df = pickle.load(f)

# 	return df[fields]

# def loader_trd_date(fields = slice(None)):	
# 	processed_path = data_processor_map['qishi_data']['trd_date']['processed_path']
# 	processed_file = os.path.join(processed_path, 'trd_date.pkl')


# 	if not os.path.exists(processed_file):
# 		processor_raw_trd_date()

# 	with open(processed_file, 'rb') as f:
# 		df = pickle.load(f)

# 	return df[fields]
