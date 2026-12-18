def evaluate(features):
    if features[7] <= 1.5:
        if features[8] <= 0.5:
            return 0.000627180940947524
        else:
            return -0.00319327350279507
    else:
        if features[8] <= 0.5:
            return -0.026399538805808583
        else:
            return 0.016791644446828638
