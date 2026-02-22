import mne
import numpy as np
from pandas import read_excel

from __future__ import annotations
import Utils.LoadUtils as LU

PreProExDir = r'D:\AIRLab_Research\Paper M\DataEpoched\SanityCheck\Final Psyco Summer (Method2).xlsx'
SetLoadDir = r'D:\AIRLab_Research\Flickering choice - Summer 2024\.set\\'
SetSaveDir = r"D:\AIRLab_Research\Paper M\DataRawICACleaned\\"

EEGAvailableSubjects = LU.get_Sn_numbers(SetLoadDir)
PreProEx = read_excel(PreProExDir)

BadICs = {}

for ii, Sub in enumerate(PreProEx['Subject Num']):

    if type(Sub) == str:

        SubInd = int(Sub[1:])

        badic = PreProEx['Reject bad ICs'][ii]

        if type(badic) == str and any(x == SubInd for x in EEGAvailableSubjects):

            BadICList = LU.str_to_int_list(badic)
            BadICs[Sub] = BadICList

for Subject in BadICs.keys():

    print(f'Working on Subject {Subject}')

    FileDir = SetLoadDir + Subject + '.set'
    RawFile = mne.io.read_raw_eeglab(FileDir)
    ICA = mne.preprocessing.read_ica_eeglab(FileDir)
    ICA.exclude = BadICs[Subject]
    RawClean = RawFile.copy()

    ICA.apply(RawClean)
    mne.export.export_raw(SetSaveDir +Subject + ".set", RawClean, fmt="eeglab", overwrite=True, verbose = True)

    print('Done!')