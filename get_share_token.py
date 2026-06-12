import requests
import json

response = requests.get('http://127.0.0.1:5000/complaints')
data = response.json()
if data['complaints']:
    complaint = data['complaints'][0]
    print(f'Complaint ID: {complaint["id"]}')
    print(f'Share Token: {complaint["share_token"]}')
    print(f'Title: {complaint["issue_type"]}')
    print(f'Status: {complaint["status"]}')
    print(f'Department: {complaint["department"]}')
    print()
    print(f'SHAREABLE LINK: http://127.0.0.1:5000/share/{complaint["share_token"]}')

