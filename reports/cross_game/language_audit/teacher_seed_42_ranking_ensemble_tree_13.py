def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.08976864699766421
            else:
                return -0.02236865005760191
        else:
            if features[9] <= 2.5:
                return 0.03184943701511131
            else:
                return 0.3045838672767566
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.07729189672776371
            else:
                return 0.10693194309939111
        else:
            if features[6] <= 0.5:
                return 0.12777266494272171
            else:
                return 0.1621228333001509
