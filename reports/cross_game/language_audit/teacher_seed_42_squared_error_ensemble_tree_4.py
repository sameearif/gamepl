def evaluate(features):
    if features[0] <= 0.5:
        if features[6] <= 0.5:
            return 0.029693145028211246
        else:
            return -0.01884587739044045
    else:
        if features[5] <= 0.5:
            return 0.09129391048739234
        else:
            return 0.045844026709034445
