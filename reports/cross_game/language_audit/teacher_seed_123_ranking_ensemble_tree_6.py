def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.02506713851438235
            else:
                return -0.1051137800771695
        else:
            if features[7] <= 0.5:
                return 0.13480843425581035
            else:
                return -0.018257181289818864
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.14885489065062255
            else:
                return 0.18061826802562506
        else:
            if features[5] <= 0.5:
                return 0.20492488101031536
            else:
                return 0.2464006588585575
