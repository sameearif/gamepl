def evaluate(features):
    if features[0] <= 0.5:
        if features[1] <= 0.5:
            if features[7] <= 0.5:
                return -0.03355556931939078
            else:
                return -0.12691308661898756
        else:
            if features[7] <= 0.5:
                return 0.15063510917555156
            else:
                return -0.0010313689163435002
    else:
        if features[1] <= 0.5:
            if features[6] <= 0.5:
                return 0.1951069143650825
            else:
                return 0.22899761559892268
        else:
            if features[4] <= 0.5:
                return 0.2547907931403427
            else:
                return 0.27918777591345306
