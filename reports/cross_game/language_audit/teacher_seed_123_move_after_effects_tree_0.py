def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                if features[4] <= 0.5:
                    if features[3] <= 0.5:
                        return 0.21702381165678455
                    else:
                        return 0.06581632653061203
                else:
                    if features[9] <= 0.5:
                        return 0.6841216216216217
                    else:
                        return 0.39453717754172857
            else:
                if features[6] <= 0.5:
                    if features[2] <= 0.5:
                        return 0.08625596768270315
                    else:
                        return 0.04574520413182484
                else:
                    if features[9] <= 0.5:
                        return 0.025831653225806453
                    else:
                        return 0.046317143776134294
        else:
            if features[7] <= 0.5:
                if features[9] <= 0.5:
                    if features[8] <= 0.5:
                        return 0.8205211726384366
                    else:
                        return 0.33219178082191775
                else:
                    if features[6] <= 0.5:
                        return 0.5945505861919231
                    else:
                        return 0.2303465765004224
            else:
                if features[4] <= 0.5:
                    if features[6] <= 0.5:
                        return 0.2975663716814162
                    else:
                        return 0.21321695760598508
                else:
                    if features[9] <= 1.5:
                        return 0.6111111111111112
                    else:
                        return 0.6461538461538462
    else:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                if features[5] <= 0.5:
                    return 0.7188852813852825
                else:
                    return 0.6487812128418567
            else:
                if features[5] <= 0.5:
                    if features[4] <= 0.5:
                        return 0.5581275720164615
                    else:
                        return 0.5365111561866134
                else:
                    return 0.6602941176470578
        else:
            if features[6] <= 0.5:
                if features[4] <= 0.5:
                    return 0.8938207861425709
                else:
                    return 0.8973906911142456
            else:
                return 0.784897025171624
