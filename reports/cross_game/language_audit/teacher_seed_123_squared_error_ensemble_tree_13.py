def evaluate(features):
    if features[8] <= 2.5:
        if features[4] <= 0.5:
            return -0.0011218162460270055
        else:
            return 0.004332466243423915
    else:
        if features[6] <= 0.5:
            return 0.06635892131922912
        else:
            return -0.006712291020589177
