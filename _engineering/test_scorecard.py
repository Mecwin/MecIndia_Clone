from io import StringIO
from pathlib import Path
from scorecard import report

header = Path('_engineering/sales-template.csv').read_text()
sample = """a,2026-01-07,US,Motor,/products/,won,1,100.35,2026-02-01,
b,2026-01-08,GB,Motor,/products/,lost,8,,2026-02-10,price
c,2026-01-08,GB,Motor,/products/,quoted,2,,,
d,2026-01-08,GB,Motor,/products/,qualified,6,,,
e,2026-01-08,GB,Motor,/products/,received,,,,
f,2026-01-08,US,Motor,/products/,spam,,,,
"""
total, = report(StringIO(header+sample),None,'USD')
assert total['genuine']==5 and total['qualified']==4 and total['quoted']==3
assert total['open_quotes']==total['won']==total['awaiting_reply']==1
assert total['qualified_pct']==80 and total['quote_pct']==75 and total['win_pct']==33.33
assert total['median_reply_hours']==4 and total['p90_reply_hours']==8
assert total['bookings']=='100.35' and total['losses']=={'price':1}
assert len(report(StringIO(header+sample),'country','USD')) == 2
for invalid in (sample*2, sample.replace('/products/', '/?name=test'), sample.replace('100.35','')):
    try:
        report(StringIO(header+invalid),None,'USD')
    except ValueError:
        continue
    raise AssertionError('Invalid record accepted')
print('Cohort, booking value, response time and deduplication checks passed.')
