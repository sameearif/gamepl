def evaluate(features):
    if features[4] <= 0.5:
        if features[8] <= 2.5:
            return -0.002978580120228771
        else:
            return 0.029193422662014627
    else:
        if features[0] <= 0.5:
            return 0.03411470643609952
        else:
            return -0.035722585395182437
