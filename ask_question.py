import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

LLM_MODEL = os.getenv('LLM_MODEL', '')
TEST = os.getenv('test', 'test0')

url = 'http://localhost:8008/query'
headers = {'Content-Type': 'application/json'}

questions = ["What were the two benefits of Minerva Square compared to Athena building?",
             "What was the one disadvantage of Minerva Square compared to Athena building?",
             "What were the three differences of Minerva Square compared to Athena building?",
             "Before Monday 28th, what was the location where the group worked?"]

with open('{}_{}_q_and_a.txt'.format(TEST, LLM_MODEL), 'w') as outfile:
    for q in questions:
        r = requests.post(url, headers=headers, data='{{ "query": "{}" }}'.format(q))
        outfile.write(q + '\n')
        outfile.write(r.text + '\n')
        outfile.write('\n')