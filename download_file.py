def download_file(filename,url):
    import requests
    response = requests.get(url)
    if response.status_code==200:
         with open(filename, "w", encoding="utf-8") as fp:
            fp.write(response.content)