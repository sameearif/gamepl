def evaluate(features):
    if features[0] <= 0.5:
        if features[2] <= 0.5:
            if features[4] <= 0.5:
                return -0.04477681621192853
            else:
                return 0.050702333802413735
        else:
            if features[7] <= 0.5:
                return 0.09981367332120261
            else:
                return -0.02646830457258548
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.06611819453533106
            else:
                return 0.08951068702278246
        else:
            if features[6] <= 0.5:
                return 0.10365318724943932
            else:
                return 0.13758352739319069
