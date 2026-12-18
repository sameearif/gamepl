def evaluate(features):
    if features[9] <= 1.5:
        if features[8] <= 0.5:
            return 0.003041278510184131
        else:
            return -0.009779682205428629
    else:
        if features[1] <= 0.5:
            return 0.014669827898509494
        else:
            return -0.0242672755554208
