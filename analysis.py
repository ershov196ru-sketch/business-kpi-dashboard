"""Prepare the dashboard fact table and build an offline, filterable HTML report."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from plotly.offline import get_plotlyjs

from data_fetch import ROOT, fetch

MEASURES = ['sales', 'profit', 'gross_sales', 'discounts', 'cogs']


def load_financials():
    data = pd.read_excel(fetch('financial.xlsx'), engine='openpyxl')
    data.columns = data.columns.str.strip().str.lower().str.replace(' ', '_')
    assert data[MEASURES + ['date', 'country', 'segment']].notna().all().all()
    assert np.allclose(data['gross_sales'] - data['discounts'], data['sales'], atol=0.02, rtol=0)
    assert np.allclose(data['sales'] - data['cogs'], data['profit'], atol=0.02, rtol=0)
    data['month'] = data['date'].dt.strftime('%Y-%m')
    return data


def aggregate(data):
    return data.groupby(['month', 'country', 'segment'], as_index=False, observed=True)[MEASURES].sum()


def kpis(data):
    amounts = data[MEASURES].sum()
    return {
        'net_sales': amounts['sales'],
        'profit': amounts['profit'],
        'margin': amounts['profit'] / amounts['sales'] if amounts['sales'] else None,
        'discount_rate': amounts['discounts'] / amounts['gross_sales'] if amounts['gross_sales'] else None,
    }


def chart(cube):
    yearly = cube.loc[cube['month'].str.startswith('2014')].groupby('segment')[['sales', 'profit']].sum()
    yearly['margin'] = 100 * yearly['profit'] / yearly['sales']
    yearly = yearly.sort_values('margin')
    fig, ax = plt.subplots(figsize=(8.6, 4), layout='constrained')
    ax.barh(yearly.index, yearly['margin'], color=np.where(yearly['margin'] < 0, '#b74a49', '#176b87'))
    ax.axvline(0, color='#475569', lw=1)
    ax.set(title='Microsoft Financial Sample | 2014 profitability by segment',
           xlabel='Profit / net sales (%)')
    fig.savefig(ROOT / 'dashboard_preview.png', dpi=145)
    plt.close(fig)


def build_dashboard(cube, output: Path):
    template = (ROOT / 'dashboard_template.html').read_text(encoding='utf-8')
    payload = cube.to_json(orient='records', force_ascii=False).replace('</', '<\\/')
    output.write_text(template.replace('__DASHBOARD_FACTS__', payload)
                      .replace('__PLOTLY_JS__', get_plotlyjs()), encoding='utf-8')


def run():
    raw = load_financials()
    cube = aggregate(raw)
    assert np.allclose(raw[MEASURES].sum(), cube[MEASURES].sum(), atol=0.02, rtol=0)
    full_year = cube['month'].str.startswith('2014')
    summary = pd.DataFrame([kpis(cube), kpis(cube.loc[full_year])],
                           index=pd.Index(['all', '2014'], name='period'))
    summary.to_csv(ROOT / 'dashboard_metrics.csv', float_format='%.6f')
    by_segment = pd.DataFrame({name: kpis(group) for name, group in cube.loc[full_year].groupby('segment')}).T
    by_segment.to_csv(ROOT / 'segment_metrics_2014.csv', float_format='%.6f')
    chart(cube)
    build_dashboard(cube, ROOT / 'dashboard.html')
    return summary


if __name__ == '__main__':
    print(run().round(4).to_string())
