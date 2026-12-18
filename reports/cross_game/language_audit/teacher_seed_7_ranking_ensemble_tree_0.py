def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.049348958333333144
            else:
                return -0.2044651619234609
        else:
            if features[7] <= 0.5:
                return 0.27369047619047915
            else:
                return -0.003906250000000019
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.27994011976047806
            else:
                return 0.3155172413793104
        else:
            if features[6] <= 0.5:
                return 0.4347619047619046
            else:
                return 0.34947916666666645
