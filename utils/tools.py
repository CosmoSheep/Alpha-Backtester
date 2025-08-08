import numpy as np
import pandas as pd
import pickle
import yaml
from functools import lru_cache


def save_pkl_file(file_name, data):
	with open(file_name, 'wb') as f:
		pickle.dump(data, f)

@lru_cache
def load_pkl_file(file_name):
	with open(file_name, 'rb') as f:
		data = pickle.load(f)

	return data

def load_yaml(config_yaml):

	with open(config_yaml, 'r') as f:
		config = yaml.safe_load(f)

	return config

def filter_univ(df, univ_name, start_date, end_date):
	from .loaders import loader_other_info
	univ = loader_other_info('univ', start_date, end_date)

	univ = univ.set_index(univ_name, append = True).query(f'date >= @start_date & date <= @end_date & {univ_name} == 1')
			#(f'@start_date <= date <= @end_date and {univ_name} == 1'))

	df = df.merge(univ[['code']], on = ['date', 'code'], how = 'right').set_index('code', append = True).sort_index()

	return df
def adjust_dynamic(input_tab, adj_tab, price_or_volume):
	field = input_tab.name
	merged = input_tab.reset_index().merge(adj_tab, on = ['date', 'code'], how = 'left')
	pivot_df = merged.reset_index().pivot(index='date', values = [field, 'cum_adjf'], columns = 'code')

	if price_or_volume == 'price':
		pivot_df[field] = pivot_df[field] * pivot_df['cum_adjf'].iloc[-1] / pivot_df['cum_adjf']
		# input_tab = input_tab * adj_tab['cum_adjf'].iloc[-1] / adj_tab['cum_adjf']
	elif price_or_volume == 'volume':
		# input_tab = input_tab / adj_tab['cum_adjf'].iloc[-1] * adj_tab['cum_adjf']
		pivot_df['volume'] = pivot_df['volume'] / pivot_df['cum_adjf'].iloc[-1] * pivot_df['cum_adjf']

	adjust_tab = pivot_df.stack().reset_index().set_index(['date', 'code'])[field]

	return adjust_tab


# Forwardly adjust prices and volumes
def adjust_forward(input_tab, adj_tab, price_or_volume):
	field = input_tab.name
	merged = input_tab.reset_index().merge(adj_tab, on = ['date', 'code'], how = 'outer')
	pivot_df = merged.reset_index().pivot(index='date', values = [field, 'cum_adjf'], columns = 'code')

	if price_or_volume == 'price':
		pivot_df[field] = pivot_df[field] / pivot_df['cum_adjf'].iloc[0] * pivot_df['cum_adjf']
	elif price_or_volume == 'volume':
		pivot_df['volume'] = pivot_df['volume'] * pivot_df['cum_adjf'].iloc[0] / pivot_df['cum_adjf']

	adjust_tab = pivot_df.stack().reset_index().set_index(['date', 'code'])[field]
	return adjust_tab

def adjust_dynamic_1min(input_tab, adj_tab, price_or_volume):
	field = input_tab.name
	merged = input_tab.reset_index().merge(adj_tab, on = ['date', 'code'], how = 'left')
	pivot_df = merged.reset_index().pivot(index=['date', 'time'], values = [field, 'cum_adjf'], columns = 'code')

	if price_or_volume == 'price':
		pivot_df[field] = pivot_df[field] * pivot_df['cum_adjf'].iloc[-1] / pivot_df['cum_adjf']
		# input_tab = input_tab * adj_tab['cum_adjf'].iloc[-1] / adj_tab['cum_adjf']
	elif price_or_volume == 'volume':
		# input_tab = input_tab / adj_tab['cum_adjf'].iloc[-1] * adj_tab['cum_adjf']
		pivot_df['volume'] = pivot_df['volume'] / pivot_df['cum_adjf'].iloc[-1] * pivot_df['cum_adjf']

	adjust_tab = pivot_df.stack().reset_index().set_index(['date', 'time', 'code'])[field]

	return adjust_tab




