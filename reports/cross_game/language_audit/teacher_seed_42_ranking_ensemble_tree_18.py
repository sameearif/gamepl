def evaluate(features):
    if features[0] <= 0.5:
        if features[2] <= 0.5:
            if features[4] <= 0.5:
                return -0.04065771966533465
            else:
                return 0.04585186270805095
        else:
            if features[7] <= 0.5:
                return 0.0890205481849191
            else:
                return -0.020917139915788006
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.0607435264820439
            else:
                return 0.08184794877448139
        else:
            if features[6] <= 0.5:
                return 0.09076360469550657
            else:
                return 0.12378475899017899
