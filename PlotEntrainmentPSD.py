import mne
import numpy as np
import matplotlib.pyplot as plt

from Utils import LoadUtils as LU
from matplotlib.gridspec import GridSpec

plt.style.use('seaborn-v0_8-paper')
# plt.style.use('default')

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams['mathtext.fontset'] = 'stix'  # You can use 'stix', 'cm', 'dejavusans', etc.
plt.rcParams['mathtext.rm'] = 'serif'    # You can set mathtext for the roman font as well
plt.rcParams['mathtext.it'] = 'serif'    # Italics font
plt.rcParams['mathtext.bf'] = 'serif'    # Boldface fontfont
plt.rcParams['text.usetex'] = True

EpochDir = r'D:\AIRLab_Research\Paper M\DataEpoched\\'
FigSaveDir = r'D:\AIRLab_Research\Paper M\Figures\Exploratory\EntrainmentExp\\'
Event = 'StimOn'

fmin, fmax = 1, 40
BW = 0.75

SetLoadDir = r"D:\AIRLab_Research\Paper M\DataRawICACleaned\\"
EEGAvailableSubjects = LU.get_Sn_numbers(SetLoadDir)

for Subject in EEGAvailableSubjects:

    EpochsFile = mne.read_epochs(EpochDir + Event + '\S' + str(Subject) + '-epo.fif', verbose = 0)
    EpochsFile._data = (EpochsFile._data - EpochsFile._data.mean(axis=2, keepdims=True)) / EpochsFile._data.std(axis=2, keepdims=True)

    psd = EpochsFile.compute_psd(
        method="multitaper",
        fmin = fmin, fmax = fmax,
        bandwidth = BW,
        adaptive=False,
        low_bias=True,
        normalization="length"
    )

    Ch_Pwelch = psd.get_data()
    Freqs = psd.freqs

    fig, ax = plt.subplots(1, 1, figsize = (5, 3), dpi = 800)

    for i in range(56):
        
        ax.plot(Freqs, 10 * np.log(np.mean(Ch_Pwelch[:, i, :], axis = 0)))

    ax.axvline(23)
    ax.axvline(26)
    ax.axvline(33)
    ax.autoscale(enable = True, axis = 'x', tight = True)
    ax.set_xlabel('Frequency (Hz)')
    ax.set_ylabel('Power $log(V^2/Hz)$')
    ax.set_title(f'PSD of Subject S{Subject}')
    plt.savefig(FigSaveDir + Event + "\\Subject" + str(Subject) + ".png")
    plt.close()