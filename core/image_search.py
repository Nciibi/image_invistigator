import webbrowser
import requests
import os

class ImageSearcher:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    def get_search_links(self) -> dict:
        """
        Returns a dictionary of high-accuracy OSINT image search engines.
        Users should open these and manually upload their image for best results/anonymity.
        """
        return {
            "Google Lens": "https://lens.google.com/",
            "Yandex Images": "https://yandex.com/images/",
            "Bing Visual Search": "https://www.bing.com/visualsearch",
            "TinEye (Exact)": "https://tineye.com/",
            "PimEyes (Face)": "https://pimeyes.com/",
            "Baidu (Asian)": "https://image.baidu.com/",
            "Sogou (Asian)": "https://pic.sogou.com/"
        }

    def open_link(self, url: str):
        webbrowser.open(url)
