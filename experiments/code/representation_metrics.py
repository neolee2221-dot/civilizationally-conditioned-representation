"""Dependency-free representation similarity metrics for CCRH-001.

Inputs are matrices represented as rows (matched observations) and columns
(features). These functions do not perform semantic matching; callers must
supply rows in a justified common observation order.
"""
from __future__ import annotations

import math


def _validate_matrix(matrix: list[list[float]]) -> tuple[int, int]:
    if not matrix or not matrix[0]:
        raise ValueError("matrix must be non-empty")
    width = len(matrix[0])
    if any(len(row) != width for row in matrix):
        raise ValueError("matrix rows must have equal length")
    if len(matrix) < 2:
        raise ValueError("at least two observations are required")
    if any(not math.isfinite(value) for row in matrix for value in row):
        raise ValueError("matrix values must be finite")
    return len(matrix), width


def _gram(matrix: list[list[float]]) -> list[list[float]]:
    n = len(matrix)
    return [[sum(a * b for a, b in zip(matrix[i], matrix[j]))
             for j in range(n)] for i in range(n)]


def _center(gram: list[list[float]]) -> list[list[float]]:
    n = len(gram)
    row_means = [sum(row) / n for row in gram]
    grand_mean = sum(row_means) / n
    return [[gram[i][j] - row_means[i] - row_means[j] + grand_mean
             for j in range(n)] for i in range(n)]


def linear_cka(x: list[list[float]], y: list[list[float]]) -> float:
    """Linear centered kernel alignment for matched observations."""
    nx, _ = _validate_matrix(x)
    ny, _ = _validate_matrix(y)
    if nx != ny:
        raise ValueError("representations must have the same observation count")
    k, l = _center(_gram(x)), _center(_gram(y))
    numerator = sum(k[i][j] * l[i][j] for i in range(nx) for j in range(nx))
    norm_k = math.sqrt(sum(v * v for row in k for v in row))
    norm_l = math.sqrt(sum(v * v for row in l for v in row))
    denominator = norm_k * norm_l
    if denominator <= 1e-15:
        raise ValueError("CKA is undefined for a constant representation")
    return numerator / denominator


def _euclidean(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((u - v) ** 2 for u, v in zip(a, b)))


def rsa_spearman(x: list[list[float]], y: list[list[float]]) -> float:
    """Spearman correlation between upper-triangle Euclidean RDM entries."""
    nx, _ = _validate_matrix(x)
    ny, _ = _validate_matrix(y)
    if nx != ny:
        raise ValueError("representations must have the same observation count")
    dx, dy = [], []
    for i in range(nx):
        for j in range(i + 1, nx):
            dx.append(_euclidean(x[i], x[j]))
            dy.append(_euclidean(y[i], y[j]))
    rx, ry = _average_ranks(dx), _average_ranks(dy)
    return _pearson(rx, ry)


def _average_ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        average = (start + 1 + end) / 2.0
        for pos in range(start, end):
            ranks[order[pos]] = average
        start = end
    return ranks


def _pearson(x: list[float], y: list[float]) -> float:
    if len(x) != len(y) or len(x) < 2:
        raise ValueError("correlation requires equally sized vectors of length >= 2")
    mx, my = sum(x) / len(x), sum(y) / len(y)
    xc, yc = [v - mx for v in x], [v - my for v in y]
    numerator = sum(a * b for a, b in zip(xc, yc))
    denominator = math.sqrt(sum(a * a for a in xc) * sum(b * b for b in yc))
    if denominator <= 1e-15:
        raise ValueError("correlation is undefined for constant distances")
    return numerator / denominator
