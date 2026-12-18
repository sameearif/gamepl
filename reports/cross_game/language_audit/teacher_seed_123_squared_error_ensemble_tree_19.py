def evaluate(features):
    if features[8] <= 2.5:
        if features[9] <= 0.5:
            return 0.001511661906544953
        else:
            return -0.0014103621700780487
    else:
        if features[7] <= 0.5:
            return 0.07563269684596183
        else:
            return -0.003640487030490091
