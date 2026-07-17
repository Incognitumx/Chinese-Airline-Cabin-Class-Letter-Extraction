import requests


class ApiCollector:

    def fetch(self, url: str, params: dict = None):

        headers = {"User-Agent": "Mozilla/5.0"}

        response = requests.get(url, headers=headers, params=params, timeout=30)
        '''
        print("请求URL:")
        print(response.url)

        print("状态码:")
        print(response.status_code)

        print("Content-Type:")
        print(response.headers.get("Content-Type"))

        print("返回前500字符:")
        print(response.text[:500])
        '''
        response.raise_for_status()

        return response.json()
