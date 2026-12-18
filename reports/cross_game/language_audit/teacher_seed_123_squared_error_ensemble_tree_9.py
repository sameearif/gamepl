def evaluate(features):
    if features[7] <= 0.5:
        if features[8] <= 2.5:
            return 0.0029645082177656855
        else:
            return 0.18306085929213994
    else:
        if features[9] <= 1.5:
            return 0.0021450748196776915
        else:
            return -0.02618630942365898
