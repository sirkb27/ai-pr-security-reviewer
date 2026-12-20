# INTENTIONALLY VULNERABLE: demo input for the reviewer. Never import or run this.
import os
import pickle

import requests


def load(blob):
    return pickle.loads(blob)


def ping(host):
    os.system("ping " + host)


def calc(expr):
    return eval(expr)


def fetch(url):
    return requests.get(url, verify=False)
