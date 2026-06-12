import requests
r = requests.get('http://127.0.0.1:5000/demo-complaint')
data = r.json()
print(f"Share Token: {data['share_token']}")
print(f"Share URL: http://127.0.0.1:5000{data['share_url']}")
