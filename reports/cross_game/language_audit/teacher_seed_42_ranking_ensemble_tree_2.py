def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.04249093142730211
            else:
                return -0.16374605432057618
        else:
            if features[7] <= 0.5:
                return 0.2261508848463233
            else:
                return -0.0007189689271467348
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.2016669634367119
            else:
                return 0.25341673868671316
        else:
            if features[4] <= 0.5:
                return 0.3485139662995293
            else:
                return 0.3699282563302171
