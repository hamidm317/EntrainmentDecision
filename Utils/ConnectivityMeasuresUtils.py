import numpy as np
from scipy.signal import hilbert

# Dispatch = {'dPLI': FasTdPLI,
#             'PLI': FasTPLI,
#             }

def MeasureConnectivity(data, type = 'PLI', Win2MeanStPo = None, WinLen = None, Channels2Inv = None):

    ChanNumbers = data.shape[0]
    TimeLength = data.shape[1]

    if Channels2Inv is None:

        Channels2Inv = np.arange(ChanNumbers)

    Indices = np.arange(ChanNumbers)

    ChannelPairs = np.array([MatrixRoller(Indices), NonRollerMatrix(Indices)]).T

    if Win2MeanStPo is None:

        Win2MeanStPo = [0]

        if WinLen is None:

            WinLen = TimeLength - 1

    elif WinLen is None:

        WinLen = TimeLength - Win2MeanStPo[-1]

    ConnFunc = globals().get(f'FasT{type}')

    ConnectionMatrix = ConnFunc(data, Win2MeanStPo, ChannelPairs, WinLen)

    return ConnectionMatrix

def MatrixRoller(Arr, mode = 'n2', axis_ = 0):

    if mode == 'n2':

        N = Arr.shape[0]
        YQF = int(N / 2)
        MQF = int(N * (N - 1) / 2)

        Arr_stack = np.roll(Arr, shift = -1, axis = axis_)

        for n in range(2, YQF + 1):

            Arr_tmp = np.roll(Arr, shift = -1 * n, axis = axis_)

            Arr_stack = np.concatenate((Arr_stack, Arr_tmp), axis = axis_)

        return Arr_stack[:MQF]
    else:

        print('NOT TODAY!')

        return 0
    
def NonRollerMatrix(Arr, mode = 'n2', axis_ = 0):

    if mode == 'n2':

        N = Arr.shape[0]
        YQF = int(N / 2)
        MQF = int(N * (N - 1) / 2)

        Arr_stack = Arr

        for _ in range(2, YQF + 1):

            Arr_stack = np.concatenate((Arr_stack, Arr), axis = axis_)

        return Arr_stack[:MQF]
    else:

        print('NOT TODAY!')

        return 0
    
def PhaseDiffCalc(data):

    PhaseData = np.angle(hilbert(data))

    # PhaseD = np.mod(MatrixRoller(PhaseData) - NonRollerMatrix(PhaseData), 2 * np.pi) - np.pi
    # PhaseD = MatrixRoller(PhaseData) - NonRollerMatrix(PhaseData)
    PhaseD = np.angle(np.exp(1j * (MatrixRoller(PhaseData) - NonRollerMatrix(PhaseData))))


    return PhaseD
    
def FasTdPLI(data, Win2MeanStPo, ChannelPairs, WinLen = 100):

    ChanNumbers = data.shape[0]

    # PhaseData = np.angle(hilbert(data))

    # PhaseDH = np.heaviside(MatrixRoller(PhaseData) - NonRollerMatrix(PhaseData), 0.5)

    PhaseDH = np.heaviside(PhaseDiffCalc(data), 0.5)

    # print(PhaseDH.shape)

    dPLIs_scr = []

    for w2msp in Win2MeanStPo:

        dPLIs_scr.append(np.mean(PhaseDH[:, w2msp : w2msp + WinLen], axis = -1))

        # print(dPLIs_scr[-1].shape)

    dPLIs = np.array(dPLIs_scr).T
        
    dPLIMatrix = np.zeros((len(Win2MeanStPo), ChanNumbers, ChanNumbers))

    for ii, dPLI in enumerate(dPLIs):


        Ch = ChannelPairs[ii, :]

        dPLIMatrix[:, Ch[0], Ch[1]] = dPLI
        dPLIMatrix[:, Ch[1], Ch[0]] = 1 - dPLI

    return dPLIMatrix

def FasTPLI(data, Win2MeanStPo, ChannelPairs, WinLen = 100):

    ChanNumbers = data.shape[0]

    # PhaseData = np.angle(hilbert(data))

    # PhaseDH = np.sign(MatrixRoller(PhaseData) - NonRollerMatrix(PhaseData))
    PhaseDH = np.sign(PhaseDiffCalc(data))

    # print(PhaseDH.shape)

    PLIs_scr = []

    for w2msp in Win2MeanStPo:

        PLIs_scr.append(np.abs(np.mean(PhaseDH[:, w2msp : w2msp + WinLen], axis = -1)))

        # print(PLIs_scr[-1].shape)

    PLIs = np.array(PLIs_scr).T
        
    PLIMatrix = np.zeros((len(Win2MeanStPo), ChanNumbers, ChanNumbers))

    for ii, PLI in enumerate(PLIs):


        Ch = ChannelPairs[ii, :]

        PLIMatrix[:, Ch[0], Ch[1]] = PLI
        PLIMatrix[:, Ch[1], Ch[0]] = PLI

    return PLIMatrix


def FasTwPLI(data, Win2MeanStPo, ChannelPairs, WinLen = 100):

    ChanNumbers = data.shape[0]

    # PhaseData = np.angle(hilbert(data))

    # PhaseDH = MatrixRoller(PhaseData) - NonRollerMatrix(PhaseData)

    PhaseDH = PhaseDiffCalc(data)

    # print(PhaseDH.shape)

    wPLIs_scr = []

    for w2msp in Win2MeanStPo:

        wPLIs_scr.append(np.abs(np.mean(PhaseDH[:, w2msp : w2msp + WinLen], axis = -1)) / np.mean(np.abs(PhaseDH[:, w2msp : w2msp + WinLen]), axis = -1))

        # print(wPLIs_scr[-1].shape)

    wPLIs = np.array(wPLIs_scr).T
        
    wPLIMatrix = np.zeros((len(Win2MeanStPo), ChanNumbers, ChanNumbers))

    for ii, PLI in enumerate(wPLIs):


        Ch = ChannelPairs[ii, :]

        wPLIMatrix[:, Ch[0], Ch[1]] = PLI
        wPLIMatrix[:, Ch[1], Ch[0]] = PLI

    return wPLIMatrix

def FasTPLV(data, Win2MeanStPo, ChannelPairs, WinLen = 100):

    ChanNumbers = data.shape[0]

    # PhaseData = np.angle(hilbert(data))

    # PhaseDH = MatrixRoller(PhaseData) - NonRollerMatrix(PhaseData)

    PhaseDH = PhaseDiffCalc(data)

    # print(PhaseDH.shape)

    PLVs_scr = []

    for w2msp in Win2MeanStPo:

        PLVs_scr.append(np.abs(np.mean(np.exp(1j * PhaseDH[:, w2msp : w2msp + WinLen]), axis = -1)))

        # print(PLVs_scr[-1].shape)

    PLVs = np.array(PLVs_scr).T
        
    PLVMatrix = np.zeros((len(Win2MeanStPo), ChanNumbers, ChanNumbers))

    for ii, PLV in enumerate(PLVs):


        Ch = ChannelPairs[ii, :]

        PLVMatrix[:, Ch[0], Ch[1]] = PLV
        PLVMatrix[:, Ch[1], Ch[0]] = PLV

    return PLVMatrix