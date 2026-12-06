"""Content-based product recommender (TF-IDF + cosine similarity)."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class Recommender:
    def __init__(self, products):
        self.products = list(products)
        self.ids = [p["id"] for p in self.products]
        docs = [f'{p["name"]} {p["brand"]} {p["category"]} {p["country"]} {p["description"]} {p["features"]}'
                for p in self.products]
        self.matrix = TfidfVectorizer(stop_words="english").fit_transform(docs)
        self.sim = cosine_similarity(self.matrix)
        self.index = {pid: i for i, pid in enumerate(self.ids)}

    def similar(self, product_id, n=4):
        if product_id not in self.index:
            return []
        scores = self.sim[self.index[product_id]].copy()
        scores[self.index[product_id]] = -1
        top = np.argsort(scores)[::-1][:n]
        return [self.products[i] for i in top]

    def for_history(self, product_ids, n=4):
        """Recommend based on a list of products the user viewed / bought / carted."""
        idx = [self.index[p] for p in product_ids if p in self.index]
        if not idx:
            return []
        scores = self.sim[idx].mean(axis=0)
        for i in idx:
            scores[i] = -1
        top = np.argsort(scores)[::-1][:n]
        return [self.products[i] for i in top]
