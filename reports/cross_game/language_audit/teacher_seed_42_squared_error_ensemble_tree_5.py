def evaluate(features):
    if features[7] <= 0.5:
        if features[4] <= 0.5:
            return 0.014116184936349693
        else:
            return 0.08126353255582056
    else:
        if features[9] <= 1.5:
            return -0.003918184484087049
        else:
            return -0.02697563771545242
