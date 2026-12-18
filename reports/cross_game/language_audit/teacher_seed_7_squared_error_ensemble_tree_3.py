def evaluate(features):
    if features[7] <= 0.5:
        if features[4] <= 0.5:
            return 0.053796977097132825
        else:
            return 0.18489323390982645
    else:
        if features[6] <= 0.5:
            return 0.006341891432951707
        else:
            return -0.02670380426559292
