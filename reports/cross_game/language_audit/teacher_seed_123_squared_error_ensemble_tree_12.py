def evaluate(features):
    if features[7] <= 1.5:
        if features[6] <= 0.5:
            return 0.0018893280806924998
        else:
            return -0.004206905741429598
    else:
        if features[4] <= 0.5:
            return 0.0132967980495081
        else:
            return -0.09167229274354663
