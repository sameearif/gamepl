def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return -0.09242638409055952
            else:
                return 0.05198534176048421
        else:
            if features[6] <= 0.5:
                return 0.1330803738474024
            else:
                return -0.032328323886458905
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.18525325385024305
            else:
                return 0.1349783352505954
        else:
            if features[5] <= 0.5:
                return 0.22407555935292356
            else:
                return 0.27266468727884474
