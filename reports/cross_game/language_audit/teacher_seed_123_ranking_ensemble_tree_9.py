def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.11409204531575295
            else:
                return -0.030879974878458352
        else:
            if features[7] <= 0.5:
                return 0.10454820877996894
            else:
                return -0.016947376609722915
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.1278582241968635
            else:
                return 0.07660312500884477
        else:
            if features[5] <= 0.5:
                return 0.15820234265283495
            else:
                return 0.18683253121795124
