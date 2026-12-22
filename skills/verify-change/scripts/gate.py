"""Join verifier reports for one graph node and candidate. Never execute evidence."""
import argparse
import json
import sys

ROLES = ('scope', 'behavior', 'tests', 'permissions')


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError('duplicate report field')
    return fields


def join(run, roles, reports):
    pending = set(roles)
    if not run.strip() or len(pending) != len(roles) or not pending.issubset(ROLES):
        raise ValueError('expected a run ID and distinct known roles')
    if not isinstance(reports, list):
        raise ValueError('expected an array of reports')
    results = {}
    for item in reports:
        if not isinstance(item, dict) or set(item) != {'run', 'role', 'status', 'evidence'}:
            raise ValueError('expected run, role, status and evidence')
        role = item['role']
        if not isinstance(role, str) or role not in pending or item['run'] != run:
            raise ValueError('unexpected role, duplicate report or wrong run')
        if item['status'] not in ('pass', 'fail', 'blocked'):
            raise ValueError(f'{role} has an invalid status')
        if not isinstance(item['evidence'], str) or not item['evidence'].strip():
            raise ValueError(f'{role} lacks evidence')
        pending.remove(role)
        results[role] = item['status']
    if pending:
        raise ValueError('missing reports for ' + ', '.join(sorted(pending)))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('run', help='unique ID for this node, candidate and attempt')
    parser.add_argument('roles', nargs='+', help=', '.join(ROLES))
    parser.add_argument('--attempt', choices=('1', '2'), action='append', default=[],
                        help='omit for a single check')
    args = parser.parse_args()
    try:
        if len(args.attempt) > 1:
            raise ValueError('supply --attempt only once')
        reports = json.load(sys.stdin, object_pairs_hook=unique_fields)
        results = join(args.run, args.roles, reports)
    except (ValueError, RecursionError) as error:
        print(json.dumps(dict(run=args.run, status='blocked', next='stop', reason=str(error))))
        return 2
    if 'blocked' in results.values():
        status, route = 'blocked', 'stop'
    elif 'fail' in results.values():
        status, route = 'fail', 'repair' if args.attempt == ['1'] else 'stop'
    else:
        status, route = 'pass', 'advance'
    print(json.dumps(dict(run=args.run, status=status, next=route, roles=results)))
    return {'pass': 0, 'fail': 1, 'blocked': 2}[status]


if __name__ == '__main__':
    sys.exit(main())
