def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.030270972140985803
            else:
                return -0.1134933048849006
        else:
            if features[6] <= 0.5:
                return 0.1275007012889632
            else:
                return -0.0205324495374078
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.17836323010639513
            else:
                return 0.21121214305880018
        else:
            if features[4] <= 0.5:
                return 0.22838808803119756
            else:
                return 0.24667047906047979
