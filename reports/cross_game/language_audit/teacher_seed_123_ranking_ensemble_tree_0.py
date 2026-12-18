def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.04837239583333339
            else:
                return -0.19833169774289108
        else:
            if features[4] <= 0.5:
                return 0.07086925287356216
            else:
                return 0.43749999999999944
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.3024278215223104
            else:
                return 0.233908045977012
        else:
            if features[6] <= 0.5:
                return 0.4661904761904768
            else:
                return 0.3026041666666666
