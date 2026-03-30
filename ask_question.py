import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

LLM_MODEL = os.getenv('LLM_MODEL', '')
TEST = os.getenv('TEST', 'test0')

url = 'http://localhost:8008/query'
headers = {'Content-Type': 'application/json'}

questions = ["What's the desired result of cabochon cutting a gemstone?",
             "What tools are needed for advanced cabochon cutting? List three tools.",
             "In which part of cutting a cabochon are scratches removed from the surface?",
             "what grit sanding pads are used for smoothing the stone?"]

with open('{}_{}_q_and_a.txt'.format(TEST, LLM_MODEL), 'w') as outfile:
    for q in questions:
        r = requests.post(url, headers=headers, data='{{ "query": "{}" }}'.format(q))
        outfile.write(q + '\n')
        outfile.write(r.text + '\n')
        outfile.write('\n')
