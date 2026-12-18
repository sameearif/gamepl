def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.03711601807846906
            else:
                return -0.14252576273268794
        else:
            if features[7] <= 0.5:
                return 0.17525104430591532
            else:
                return -0.0022073913983366843
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.21349637278298297
            else:
                return 0.24819672342576526
        else:
            if features[4] <= 0.5:
                return 0.28550048363538233
            else:
                return 0.31739368394709705
