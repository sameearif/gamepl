def evaluate(features):
    if features[0] <= 0.5:
        if features[4] <= 0.5:
            if features[2] <= 0.5:
                return -0.05702623787749597
            else:
                return 0.023698817700469752
        else:
            if features[7] <= 0.5:
                return 0.13424709166373577
            else:
                return 0.013515154974188747
    else:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                return 0.10861628680815728
            else:
                return 0.05649020713643735
        else:
            if features[5] <= 0.5:
                return 0.1353448161002413
            else:
                return 0.15854363223143955
