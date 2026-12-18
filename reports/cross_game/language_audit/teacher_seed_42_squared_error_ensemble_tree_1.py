def evaluate(features):
    if features[7] <= 0.5:
        if features[1] <= 0.5:
            return 0.17596513193659818
        else:
            return 0.40296591988720226
    else:
        if features[1] <= 0.5:
            return -0.006441956492012952
        else:
            return 0.0796117070895528
