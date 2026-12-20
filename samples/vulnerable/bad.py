# INTENTIONALLY VULNERABLE: demo input for the reviewer. Never import or run this.
import os
import pickle

import requests


def load(data):
    return pickle.loads(data)


def run(cmd):
    os.system("ping " + cmd)


def fetch(url):
    return requests.get(url, verify=False)