import requests
url='https://www.amazon.in/GOBOULT-Formerly-Headphones-Bluetooth-CombatTMGaming/dp/B0FNNC3FKY'
headers={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.121 Safari/537.36","Accept-Language":"en-US, en;q=0.9"}
resp=requests.get(url, headers=headers)
print('Status:', resp.status_code)
text=resp.text
open('debug_amazon_snippet.html','w', encoding='utf-8').write(text[:20000])
print('Wrote debug_amazon_snippet.html with first 20k chars')
