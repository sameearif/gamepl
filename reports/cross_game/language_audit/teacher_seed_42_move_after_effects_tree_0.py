def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                if features[4] <= 0.5:
                    if features[3] <= 0.5:
                        return 0.22304839374339522
                    else:
                        return 0.10578231292516965
                else:
                    if features[9] <= 0.5:
                        return 0.6140202702702703
                    else:
                        return 0.31373292867981667
            else:
                if features[4] <= 0.5:
                    if features[9] <= 0.5:
                        return 0.029721316335606738
                    else:
                        return 0.04640813731722779
                else:
                    if features[9] <= 1.5:
                        return 0.11982434127979935
                    else:
                        return 0.03150000000000004
        else:
            if features[7] <= 0.5:
                if features[9] <= 0.5:
                    if features[8] <= 0.5:
                        return 0.8915309446254074
                    else:
                        return 0.4640410958904109
                else:
                    if features[6] <= 0.5:
                        return 0.6223404255319158
                    else:
                        return 0.33939137785291595
            else:
                if features[4] <= 0.5:
                    if features[9] <= 0.5:
                        return 0.3707729468599034
                    else:
                        return 0.2565789473684208
                else:
                    if features[8] <= 1.5:
                        return 0.4158415841584164
                    else:
                        return 0.5416666666666666
    else:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                if features[5] <= 0.5:
                    return 0.6777597402597416
                else:
                    return 0.6365933412604063
            else:
                if features[6] <= 0.5:
                    if features[5] <= 0.5:
                        return 0.5304259634888445
                    else:
                        return 0.5286764705882341
                else:
                    return 0.6064814814814821
        else:
            if features[4] <= 0.5:
                if features[5] <= 0.5:
                    return 0.8627002288329515
                else:
                    return 0.8810792804796789
            else:
                return 0.931064880112835
