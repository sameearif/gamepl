def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.03279666126308647
            else:
                return -0.11474528727907639
        else:
            if features[4] <= 0.5:
                return 0.04636116694123749
            else:
                return 0.2670574218041242
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.15691607973476898
            else:
                return 0.20332210918194588
        else:
            if features[6] <= 0.5:
                return 0.24602846936362086
            else:
                return 0.2665073636673228
