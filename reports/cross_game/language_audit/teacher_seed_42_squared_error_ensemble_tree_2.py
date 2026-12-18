def evaluate(features):
    if features[0] <= 0.5:
        if features[4] <= 0.5:
            return 0.02201218011458319
        else:
            return 0.17593637094598893
    else:
        if features[3] <= 0.5:
            return 0.2386892386534946
        else:
            return 0.15927312539473323
