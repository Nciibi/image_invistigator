import webbrowser

class ImageSearcher:
    def __init__(self):
        pass

    def get_search_links(self) -> dict:
        """
        Returns a dictionary of anonymous image search engine upload links.
        The user can click these to open the search engines in their default browser
        and manually upload the image, which maintains anonymity and avoids scraping blocks.
        """
        return {
            "Google Lens": "https://images.google.com/",
            "Yandex Images": "https://yandex.com/images/",
            "Bing Visual Search": "https://www.bing.com/visualsearch"
        }

    def open_link(self, url: str):
        webbrowser.open(url)
