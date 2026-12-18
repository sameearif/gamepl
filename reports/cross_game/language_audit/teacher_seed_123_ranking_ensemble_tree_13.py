def evaluate(features):
    if features[0] <= 0.5:
        if features[9] <= 1.5:
            if features[4] <= 0.5:
                return -0.051336689290574035
            else:
                return 0.054151543677379364
        else:
            if features[7] <= 0.5:
                return 0.11745114848705578
            else:
                return -0.03484979961412133
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.09204230895058163
            else:
                return 0.04413770063566541
        else:
            if features[4] <= 0.5:
                return 0.13576141647017168
            else:
                return 0.11245190845629748
