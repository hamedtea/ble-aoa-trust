"""Chapter 5.5 RBF network: M = 300 Gaussian bumps at k-means centres of the training features (Eq. 31), ridge output layer (Eq. 34).
Width: s_c^2 = mean over centres of the squared distance to the 5 nearest other centres (one scalar)."""
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from sklearn.cluster import KMeans
from scipy.spatial.distance import cdist


class RBF:
    def __init__(self, M=300, ridge=1e-2, seed=0, n_init=1):
        self.M, self.ridge, self.seed, self.n_init = M, ridge, seed, n_init

    def phi(self, f):
        return np.exp(-cdist(f, self.C, "sqeuclidean") / (2 * self.sc2))

    def fit(self, f, T):
        km = KMeans(self.M, n_init=self.n_init, random_state=self.seed).fit(f)
        self.C = km.cluster_centers_
        dc = np.sort(cdist(self.C, self.C, "sqeuclidean"), 1)[:, 1:6]    # 5 nearest other centres
        self.sc2 = dc.mean()
        self.sc = float(np.sqrt(self.sc2))
        Ph = self.phi(f)
        self.W = cho_solve(cho_factor(Ph.T @ Ph + self.ridge * np.eye(self.M)), Ph.T @ T)
        return self

    def predict(self, f):
        Pe = self.phi(f)
        return Pe @ self.W, Pe
