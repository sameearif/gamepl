def evaluate(features):
    if features[0] <= 0.5:
        if features[9] <= 0.5:
            if features[1] <= 0.5:
                return -0.09370101034540163
            else:
                return -0.004065371928974398
        else:
            if features[7] <= 0.5:
                return 0.0435916904741863
            else:
                return -0.03201820323913966
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.06593138784810633
            else:
                return 0.09513443998772458
        else:
            if features[4] <= 0.5:
                return 0.11859456522365612
            else:
                return 0.09315610323820823
