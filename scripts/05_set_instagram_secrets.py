#!/usr/bin/env python3
"""Run by hand, once. Saves IG_USER_ID and IG_ACCESS_TOKEN as GitHub secrets.

Asks for a user token from the Graph API Explorer and the app secret (both hidden),
exchanges them for a long-lived Page token, and hands the values to `gh`.
Nothing secret is printed or written to disk.
"""
import getpass, json, subprocess, sys, urllib.error, urllib.parse, urllib.request

APP_ID = '1158513273846267'
IG_USERNAME = 'openatlas.surrealism'
REPO = 'rossjtorres-art/open-atlas'
BASE = 'https://graph.facebook.com/v26.0'

def api(path, **params):
    url = f'{BASE}/{path}?' + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        # Print Meta's message only; the URL holds secrets.
        sys.exit('Meta error: ' + json.load(e).get('error', {}).get('message', str(e.code)))

def set_secret(name, value):
    subprocess.run(['gh', 'secret', 'set', name, '--repo', REPO], input=value, text=True, check=True)

def main():
    short = getpass.getpass('User token from Graph API Explorer (hidden): ').strip()
    secret = getpass.getpass('App secret (hidden): ').strip()
    long_token = api('oauth/access_token', grant_type='fb_exchange_token', client_id=APP_ID,
                     client_secret=secret, fb_exchange_token=short)['access_token']
    pages = api('me/accounts', fields='name,access_token,instagram_business_account{id,username}',
                limit=100, access_token=long_token).get('data', [])
    for p in pages:
        ig = p.get('instagram_business_account') or {}
        if ig.get('username') == IG_USERNAME:
            set_secret('IG_USER_ID', ig['id'])
            set_secret('IG_ACCESS_TOKEN', p['access_token'])
            print(f"Saved both secrets for @{IG_USERNAME} (Page: {p['name']}).")
            return
    sys.exit(f'No Page linked to @{IG_USERNAME} in this token. Pages seen: '
             + (', '.join(p['name'] for p in pages) or 'none'))

if __name__ == '__main__':
    main()
