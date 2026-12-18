def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.10411192477476416
            else:
                return -0.03373410329685636
        else:
            if features[7] <= 0.5:
                return 0.09057092355824263
            else:
                return -0.004882401879505359
    else:
        if features[3] <= 0.5:
            if features[1] <= 0.5:
                return 0.14438466423842597
            else:
                return 0.1605073109720646
        else:
            if features[6] <= 0.5:
                return 0.10615287193901633
            else:
                return 0.14502083490106615
