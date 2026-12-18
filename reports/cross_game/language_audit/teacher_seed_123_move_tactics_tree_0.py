def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[4] <= 0.5:
                if features[3] <= 0.5:
                    if features[6] <= 0.5:
                        return 0.18239453484415064
                    else:
                        return 0.12381816059547837
                else:
                    if features[6] <= 0.5:
                        return 0.07614213197969635
                    else:
                        return 0.036936848317922884
            else:
                if features[2] <= 0.5:
                    if features[3] <= 0.5:
                        return 0.3467091053768327
                    else:
                        return 0.3164600550964187
                else:
                    if features[3] <= 0.5:
                        return 0.24999999999999997
                    else:
                        return 0.1495664739884392
        else:
            if features[4] <= 0.5:
                if features[6] <= 0.5:
                    if features[2] <= 0.5:
                        return 0.4951347305389217
                    else:
                        return 0.37865853658536525
                else:
                    if features[2] <= 0.5:
                        return 0.36210554229647285
                    else:
                        return 0.2505144032921814
            else:
                if features[2] <= 0.5:
                    return 0.6380208333333328
                else:
                    return 0.7107638888888878
    else:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                if features[5] <= 0.5:
                    return 0.7188852813852824
                else:
                    return 0.6487812128418569
            else:
                if features[5] <= 0.5:
                    if features[4] <= 0.5:
                        return 0.5581275720164615
                    else:
                        return 0.5365111561866132
                else:
                    return 0.660294117647058
        else:
            if features[6] <= 0.5:
                if features[5] <= 0.5:
                    return 0.8973906911142456
                else:
                    return 0.8938207861425711
            else:
                return 0.7848970251716242
