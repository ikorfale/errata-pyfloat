"""Dump the raw float outputs of the probes that changed at a minor boundary, for an ulp comparison (ulps.py)."""
import json, math, random, statistics
exec(open("probe.py").read().split("P = {}")[0])   # the same X grid as probe.py
S = [X[i:i + 23] for i in range(0, 2000, 23)]
d = statistics.NormalDist(0.3, 1.7)
def T(f, *a):
    try: return f(*a)
    except Exception as e: return "E:" + type(e).__name__
out = {"sum": [sum(X[i:i + 37]) for i in range(0, len(X), 7)],
       "correlation": [T(statistics.correlation, s[:-1], s[1:]) for s in S],
       "covariance": [T(statistics.covariance, s[:-1], s[1:]) for s in S],
       "linear_regression.slope": [T(lambda a, b: statistics.linear_regression(a, b).slope, s[:-1], s[1:]) for s in S],
       "NormalDist.cdf": [d.cdf(x) for x in X[:800]]}
print(json.dumps(out))
