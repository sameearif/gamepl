def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.04000017191534293
            else:
                return -0.156900759624825
        else:
            if features[4] <= 0.5:
                return 0.04856439036007951
            else:
                return 0.36529638784551666
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.2514508073803917
            else:
                return 0.1914937069384653
        else:
            if features[6] <= 0.5:
                return 0.36573442625124225
            else:
                return 0.26067005834131063
