def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.04094796329553894
            else:
                return -0.16059061234910185
        else:
            if features[7] <= 0.5:
                return 0.2039800531467056
            else:
                return -0.0032642174452813676
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.23367606744372396
            else:
                return 0.26895353936700683
        else:
            if features[4] <= 0.5:
                return 0.3209204907346344
            else:
                return 0.36163821088328096
