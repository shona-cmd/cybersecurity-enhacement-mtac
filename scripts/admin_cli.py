"""Simple admin CLI to issue admin or device tokens for MTAC operators.

Usage:
  python3 scripts/admin_cli.py --admin-token   # prints an admin token
  python3 scripts/admin_cli.py --issue device_id role  # requires ZTA_SECRET_KEY env and prints token
"""
import os
import sys
import argparse

# Ensure project root on sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from zero_trust_auth import ZeroTrustAuth


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--admin-token', action='store_true', help='Print a short-lived admin token (dev use)')
    group.add_argument('--issue', nargs=2, metavar=('DEVICE_ID', 'ROLE'), help='Issue token for DEVICE_ID with ROLE')
    args = parser.parse_args()

    # For CLI convenience use test_mode True to allow DEVICE_PASSWORD fallback in dev
    auth = ZeroTrustAuth(test_mode=True)

    if args.admin_token:
        t = auth.issue_token('admin_user', ttl_hours=24, role='admin')
        print(t['token'])
        return

    if args.issue:
        device_id, role = args.issue
        # In a real setup require admin token or other verification; CLI assumes operator has access
        t = auth.issue_token(device_id, ttl_hours=24, role=role)
        print(t['token'])


if __name__ == '__main__':
    main()
