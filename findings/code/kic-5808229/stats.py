import numpy as np


def cluster_covariance(j, residual, e, groups):
    wj = j / e[:, None]
    bread = np.linalg.pinv(wj.T @ wj)
    scores = j * (residual / e ** 2)[:, None]
    _, inverse = np.unique(groups, return_inverse=True)
    summed = np.zeros((inverse.max() + 1, j.shape[1]))
    np.add.at(summed, inverse, scores)
    correction = len(summed) / (len(summed) - 1) * (len(e) - 1) / (len(e) - j.shape[1])
    return correction * bread @ (summed.T @ summed) @ bread
