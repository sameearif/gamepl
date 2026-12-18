def evaluate(features):
    if features[0] <= 0.5:
        if features[9] <= 1.5:
            if features[4] <= 0.5:
                return -0.045676099346668234
            else:
                return 0.04584788101156345
        else:
            if features[7] <= 0.5:
                return 0.10948241817642625
            else:
                return -0.023358553237977392
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.07858634796699748
            else:
                return 0.03617623751071958
        else:
            if features[4] <= 0.5:
                return 0.11065999808218917
            else:
                return 0.08609338951997111
