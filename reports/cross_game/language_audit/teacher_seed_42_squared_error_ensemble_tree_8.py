def evaluate(features):
    if features[2] <= 0.5:
        if features[1] <= 0.5:
            return -0.007463194964136229
        else:
            return 0.011356460640502193
    else:
        if features[8] <= 2.5:
            return 0.011590972641205483
        else:
            return 0.43862903182954927
