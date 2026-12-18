def evaluate(features):
    if features[7] <= 0.5:
        if features[1] <= 0.5:
            return 0.17906714206684407
        else:
            return 0.37070550737073216
    else:
        if features[4] <= 0.5:
            return 0.006113414378046456
        else:
            return 0.16399587819158243
