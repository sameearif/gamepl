def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return -0.07677225518033923
            else:
                return 0.05236299790603084
        else:
            if features[4] <= 0.5:
                return 0.02654484766769424
            else:
                return 0.22914738701367376
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.15436962109258132
            else:
                return 0.10306281489609814
        else:
            if features[5] <= 0.5:
                return 0.18500230833958953
            else:
                return 0.220902304626069
