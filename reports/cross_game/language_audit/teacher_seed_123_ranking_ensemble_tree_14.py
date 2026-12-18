def evaluate(features):
    if features[7] <= 0.5:
        if features[1] <= 0.5:
            if features[0] <= 0.5:
                return -0.009942724801557008
            else:
                return 0.0827138399806673
        else:
            if features[6] <= 0.5:
                return 0.12765569677000338
            else:
                return 0.033710554821832744
    else:
        if features[9] <= 0.5:
            if features[4] <= 0.5:
                return -0.09569841795432664
            else:
                return -0.1381628058814954
        else:
            if features[1] <= 0.5:
                return -0.048044621271666886
            else:
                return 0.012301288108963485
