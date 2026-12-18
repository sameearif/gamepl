def evaluate(features):
    if features[0] <= 0.5:
        if features[6] <= 0.5:
            return 0.03011686157722959
        else:
            return -0.022737710460568838
    else:
        if features[3] <= 0.5:
            return 0.08506469266070561
        else:
            return 0.043429267228320634
