def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[9] <= 0.5:
                return -0.10905348209720285
            else:
                return -0.03532207500890223
        else:
            if features[7] <= 0.5:
                return 0.10108652168643784
            else:
                return -0.0008547332378431201
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.10725065027745065
            else:
                return 0.14443431861173758
        else:
            if features[6] <= 0.5:
                return 0.17086918932145795
            else:
                return 0.20382637678816157
