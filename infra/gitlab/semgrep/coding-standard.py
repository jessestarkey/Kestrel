# Test cases for coding-standard.yml. Each ruleid line must match and each ok line must not.
import hashlib
import os
import pickle
import ssl
import subprocess

import requests
import torch
from flask import Flask


def commands(user_input, cursor, name):
    # ruleid: kestrel-python-eval
    eval(user_input)
    # ok: kestrel-python-eval
    eval("1 + 1")
    # ruleid: kestrel-python-shell
    subprocess.run("ls " + user_input, shell=True)
    # ok: kestrel-python-shell
    subprocess.run(["ls", user_input])
    # ruleid: kestrel-python-shell
    os.system(user_input)

    # ruleid: kestrel-python-sql-concat
    cursor.execute("SELECT * FROM tracks WHERE name = '" + name + "'")
    # ruleid: kestrel-python-sql-concat
    cursor.execute(f"SELECT * FROM tracks WHERE name = '{name}'")
    # ok: kestrel-python-sql-concat
    cursor.execute("SELECT * FROM tracks WHERE name = %s", (name,))


def models(path):
    # ruleid: kestrel-python-pickle
    pickle.load(open(path, "rb"))
    # ruleid: kestrel-python-pickle
    torch.load(path)
    # ok: kestrel-python-pickle
    torch.load(path, weights_only=True)


def transport(url):
    # ruleid: kestrel-python-tls-verify
    requests.get(url, verify=False)
    # ok: kestrel-python-tls-verify
    requests.get(url)
    # ruleid: kestrel-python-tls-verify
    ssl._create_unverified_context()


def hashes(data):
    # ruleid: kestrel-python-weak-hash
    hashlib.md5(data)
    # ruleid: kestrel-python-weak-hash
    hashlib.sha1(data)
    # ok: kestrel-python-weak-hash
    hashlib.md5(data, usedforsecurity=False)
    # ok: kestrel-python-weak-hash
    hashlib.sha256(data)


app = Flask(__name__)
# ruleid: kestrel-python-flask-debug
app.run(debug=True)
# ok: kestrel-python-flask-debug
app.run()
