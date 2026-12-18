def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.10356611739402341
            else:
                return -0.03130028750217506
        else:
            if features[4] <= 0.5:
                return 0.02908346825865678
            else:
                return 0.16424526630574865
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.09926923087972563
            else:
                return 0.13520356574266665
        else:
            if features[6] <= 0.5:
                return 0.15751018709899775
            else:
                return 0.19141744412750575
