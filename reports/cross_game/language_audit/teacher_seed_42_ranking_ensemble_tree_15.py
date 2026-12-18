def evaluate(features):
    if features[0] <= 0.5:
        if features[9] <= 1.5:
            if features[1] <= 0.5:
                return -0.05296490362296279
            else:
                return 0.015433202148364756
        else:
            if features[7] <= 0.5:
                return 0.105961378760566
            else:
                return -0.030103538677565083
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.06849012630578219
            else:
                return 0.09401276143599543
        else:
            if features[6] <= 0.5:
                return 0.11099267784832638
            else:
                return 0.14523225963026795
