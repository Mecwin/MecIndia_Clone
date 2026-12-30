"""Private sales cohort report. Use a de-identified export outside the public site."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
from statistics import median
from urllib.parse import urlsplit

FIELDS = 'id received country family landing stage reply_hours booked_value closed loss_reason'.split()
STAGES = {'spam', 'received', 'qualified', 'quoted', 'won', 'lost', 'unqualified'}


def cohorts(rows, group):
    result = defaultdict(list)
    known = set()
    for n, row in enumerate(rows, 2):
        try:
            assert row['id'] and row['id'] not in known
            known.add(row['id'])
            start = date.fromisoformat(row['received'])
            stage = row['stage']
            assert stage in STAGES and row['country'] and row['family']
            assert row['landing'].startswith('/') and not row['landing'].startswith('//')
            path = urlsplit(row['landing']).path
            assert path == row['landing']
            hours = float(row['reply_hours']) if row['reply_hours'] else None
            assert hours is None or 0 <= hours < float('inf')
            value = Decimal(row['booked_value'] or '0')
            assert value.is_finite() and (value > 0 if stage == 'won' else value == 0)
            closed = date.fromisoformat(row['closed']) if row['closed'] else None
            assert bool(closed) == (stage in {'won', 'lost'})
            assert closed is None or closed >= start
            assert (stage != 'lost' or row['loss_reason'])
        except (ArithmeticError, AssertionError, KeyError, ValueError, TypeError):
            raise ValueError(f'Invalid or duplicate sales record at row {n}') from None
        week = (start-timedelta(days=start.weekday())).isoformat()
        segment = row[group] if group else 'All'
        result[week,segment].append((stage,hours,value,(closed-start).days if closed else None,row['loss_reason']))
    return result


def rate(n, d):
    return round(n*100/d, 2) if d else None


def metrics(rows):
    counts = Counter(r[0] for r in rows)
    genuine = len(rows)-counts['spam']
    quoted = counts['quoted']+counts['won']+counts['lost']
    qualified = quoted+counts['qualified']
    replies = sorted(h for s,h,*_ in rows if h is not None and s != 'spam')
    cycles = [r[3] for r in rows if r[3] is not None]
    return dict(received=len(rows), genuine=genuine, genuine_pct=rate(genuine,len(rows)),
                qualified=qualified, qualified_pct=rate(qualified,genuine),
                quoted=quoted, quote_pct=rate(quoted,qualified),
                open_quotes=counts['quoted'], won=counts['won'], win_pct=rate(counts['won'],quoted),
                bookings=str(sum(r[2] for r in rows)), awaiting_reply=genuine-len(replies),
                median_reply_hours=median(replies) if replies else None,
                p90_reply_hours=replies[(9*len(replies)-1)//10] if replies else None,
                median_cycle_days=median(cycles) if cycles else None,
                losses=dict(Counter(r[4] for r in rows if r[0]=='lost')))


def report(file, group, currency):
    records = csv.DictReader(file)
    if records.fieldnames != FIELDS:
        raise ValueError('Use only the columns in sales-template.csv, in the same order.')
    return [dict(week=week, group=group or 'total', segment=segment, currency=currency, **metrics(rows))
            for (week,segment),rows in sorted(cohorts(records,group).items())]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export', type=Path)
    parser.add_argument('--group', choices=['country','family','landing'])
    parser.add_argument('--currency', required=True, help='Common reporting currency of all booked values')
    args = parser.parse_args()
    if args.export.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error('Keep sales records outside the repository.')
    with args.export.open(encoding='utf-8-sig', newline='') as file:
        print(json.dumps(report(file,args.group,args.currency), indent=2, ensure_ascii=False))
