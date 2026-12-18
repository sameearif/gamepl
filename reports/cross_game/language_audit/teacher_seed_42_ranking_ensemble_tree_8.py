def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.11464496264220941
            else:
                return -0.03962346200424885
        else:
            if features[4] <= 0.5:
                return 0.03505050204101219
            else:
                return 0.19493330164206152
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.11779771336290279
            else:
                return 0.15766525225924194
        else:
            if features[6] <= 0.5:
                return 0.18460225963102064
            else:
                return 0.21647584122478827
