def evaluate(features):
    if features[0] <= 0.5:
        if features[9] <= 0.5:
            if features[1] <= 0.5:
                return -0.08605782012436876
            else:
                return -0.007851496523389505
        else:
            if features[7] <= 0.5:
                return 0.03984388443600506
            else:
                return -0.02543642383072433
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.05823865681166199
            else:
                return 0.08323215821093163
        else:
            if features[4] <= 0.5:
                return 0.09808016776889351
            else:
                return 0.07306717086181132
