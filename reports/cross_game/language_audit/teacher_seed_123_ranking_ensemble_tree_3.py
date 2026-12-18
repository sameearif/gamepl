def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.03620743642249415
            else:
                return -0.14009769199018832
        else:
            if features[6] <= 0.5:
                return 0.1625388932316927
            else:
                return -0.040914899990666456
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.22752201388321566
            else:
                return 0.1722432259327413
        else:
            if features[5] <= 0.5:
                return 0.2729812274992206
            else:
                return 0.33936870867625335
