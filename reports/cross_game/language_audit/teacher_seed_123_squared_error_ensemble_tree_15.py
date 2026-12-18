def evaluate(features):
    if features[9] <= 2.5:
        if features[8] <= 2.5:
            return -0.00046219672757179595
        else:
            return 0.008324968604378792
    else:
        if features[6] <= 0.5:
            return -0.005427592713949963
        else:
            return 0.14167355857279906
