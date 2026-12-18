def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                if features[6] <= 0.5:
                    if features[4] <= 0.5:
                        return 0.19439052672708446
                    else:
                        return 0.26575331216467746
                else:
                    if features[2] <= 0.5:
                        return 0.11094546209964216
                    else:
                        return 0.14988151658767765
            else:
                if features[4] <= 0.5:
                    if features[6] <= 0.5:
                        return 0.07155408043732972
                    else:
                        return 0.04997048986818848
                else:
                    if features[2] <= 0.5:
                        return 0.14944903581267235
                    else:
                        return 0.1936416184971096
        else:
            if features[6] <= 0.5:
                if features[2] <= 0.5:
                    if features[5] <= 0.5:
                        return 0.48177083333333304
                    else:
                        return 0.5276946107784428
                else:
                    if features[4] <= 0.5:
                        return 0.4117886178861784
                    else:
                        return 0.587847222222221
            else:
                if features[2] <= 0.5:
                    return 0.42654468310792804
                else:
                    return 0.20473251028806608
    else:
        if features[1] <= 0.5:
            if features[3] <= 0.5:
                if features[5] <= 0.5:
                    return 0.6960227272727284
                else:
                    return 0.6914387633769338
            else:
                if features[6] <= 0.5:
                    if features[5] <= 0.5:
                        return 0.5583164300202844
                    else:
                        return 0.556862745098038
                else:
                    return 0.62962962962963
        else:
            if features[4] <= 0.5:
                if features[6] <= 0.5:
                    return 0.8452698201199194
                else:
                    return 0.8335240274599537
            else:
                return 0.9173131170662908
