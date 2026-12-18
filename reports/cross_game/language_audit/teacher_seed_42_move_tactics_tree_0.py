def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                if features[4] <= 0.5:
                    if features[6] <= 0.5:
                        return 0.18246385762361697
                    else:
                        return 0.12377326641107092
                else:
                    if features[2] <= 0.5:
                        return 0.3076901216323745
                    else:
                        return 0.06249999999999999
            else:
                if features[4] <= 0.5:
                    if features[6] <= 0.5:
                        return 0.05886372510738
                    else:
                        return 0.04426519771788339
                else:
                    if features[2] <= 0.5:
                        return 0.21763085399449042
                    else:
                        return 0.14414739884393052
        else:
            if features[4] <= 0.5:
                if features[2] <= 0.5:
                    if features[5] <= 0.5:
                        return 0.44053301511535387
                    else:
                        return 0.5121257485029937
                else:
                    if features[5] <= 0.5:
                        return 0.3256172839506176
                    else:
                        return 0.39004065040650315
            else:
                if features[2] <= 0.5:
                    return 0.5468749999999998
                else:
                    return 0.6527777777777763
    else:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                if features[5] <= 0.5:
                    return 0.6777597402597413
                else:
                    return 0.6365933412604062
            else:
                if features[6] <= 0.5:
                    if features[5] <= 0.5:
                        return 0.5304259634888444
                    else:
                        return 0.5286764705882339
                else:
                    return 0.606481481481482
        else:
            if features[4] <= 0.5:
                if features[6] <= 0.5:
                    return 0.8810792804796798
                else:
                    return 0.8627002288329517
            else:
                return 0.931064880112835
