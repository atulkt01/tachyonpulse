import time
import urllib.request

URL = "http://127.0.0.1:8000/block"

for i in range(200):
    urllib.request.urlopen(URL).read()
    time.sleep(0.01)

print("Done: sent 200 requests")
