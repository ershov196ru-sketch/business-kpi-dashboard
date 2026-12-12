import pandas as pd
import pytest

from analysis import aggregate, kpis


def test_dashboard_rollup_preserves_amounts_and_weighted_margin():
    sample = pd.DataFrame({
        'month': ['2014-01', '2014-01'], 'country': ['Canada', 'Canada'],
        'segment': ['Government', 'Government'], 'sales': [100, 900],
        'profit': [50, -90], 'gross_sales': [110, 1000], 'discounts': [10, 100], 'cogs': [50, 990],
    })
    result = aggregate(sample)
    stats = kpis(result)
    assert len(result) == 1
    assert stats['net_sales'] == 1000
    assert stats['profit'] == -40
    assert stats['margin'] == pytest.approx(-0.04)
    assert stats['discount_rate'] == pytest.approx(110 / 1110)


def test_empty_filter_has_no_ratio():
    sample = pd.DataFrame(columns=['sales','profit','gross_sales','discounts','cogs'], dtype=float)
    assert kpis(sample)['margin'] is None
    assert kpis(sample)['discount_rate'] is None
