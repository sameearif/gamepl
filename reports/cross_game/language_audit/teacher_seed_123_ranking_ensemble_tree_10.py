def evaluate(features):
    if features[0] <= 0.5:
        if features[4] <= 0.5:
            if features[1] <= 0.5:
                return -0.06068850332536646
            else:
                return 0.019833314256752128
        else:
            if features[7] <= 0.5:
                return 0.15331062310218593
            else:
                return 0.012926070033012773
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.10085739387373242
            else:
                return 0.1332258576933376
        else:
            if features[5] <= 0.5:
                return 0.14631979883373203
            else:
                return 0.1717370269918967
